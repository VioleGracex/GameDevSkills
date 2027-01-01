// Shared kit: edit the copy in _shared/ReachGuard only, then re-stamp. See README.md there.
#include "PFXReachGuard.h"

#include "CollisionQueryParams.h"
#include "Components/CapsuleComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"

DEFINE_LOG_CATEGORY_STATIC(LogPFXReachGuard, Log, All);

void FPFXReachGuard::Init(ACharacter* InOwner, const TCHAR* InWho)
{
	Owner = InOwner;
	Who = InWho;
	Reset();
}

void FPFXReachGuard::Reset()
{
	Turn = TurnL = FQuat::Identity;
	Slide = HoldT = 0.f;
	LastYaw = Owner.IsValid() ? float(Owner->GetActorRotation().Yaw) : 0.f;
	bSwinging = bHitWorld = bHasLast = false;
	BadWorld = BadBody = BadArm = 0;
}

void FPFXReachGuard::ClearWeapon()
{
	Weapon = nullptr;
	Reset();
}

void FPFXReachGuard::SetWeapon(UPrimitiveComponent* InWeapon, const FVector& GripLocal, const FVector& AxisLocal, EPFXReachHold InHold)
{
	Weapon = InWeapon;
	Hold = InHold;
	GripL = GripLocal;
	AxisL = AxisLocal.GetSafeNormal();
	Reset();
	if (!InWeapon)
	{
		return;
	}
	const FBox B = InWeapon->CalcBounds(FTransform::Identity).GetBox();
	const FVector S = InWeapon->GetComponentTransform().GetScale3D().GetAbs();
	Front = Back = 0.f;
	for (int32 I = 0; I < 8; ++I)
	{
		const FVector C((I & 1) ? B.Max.X : B.Min.X, (I & 2) ? B.Max.Y : B.Min.Y, (I & 4) ? B.Max.Z : B.Min.Z);
		const float D = float(((C - GripL) * S) | AxisL);
		Front = FMath::Max(Front, D);
		Back = FMath::Max(Back, -D);
	}
	Thick = FMath::Clamp(float((B.GetExtent() * S).GetMin()), 1.f, 6.f);
	if (Front < 5.f)
	{
		UE_LOG(LogPFXReachGuard, Error, TEXT("QA-VIOLATION reach-guard-setup %s: nothing in front of the grip, check Grip and Axis"), *Who);
	}
}

FCollisionQueryParams FPFXReachGuard::Params() const
{
	FCollisionQueryParams Q(SCENE_QUERY_STAT(PFXReachGuard), Config.bTraceComplex, Owner.Get());
	if (const UPrimitiveComponent* W = Weapon.Get())
	{
		Q.AddIgnoredComponent(W);
	}
	if (const ACharacter* O = Owner.Get())
	{
		for (TActorIterator<ACharacter> It(O->GetWorld()); It; ++It)
		{
			Q.AddIgnoredActor(*It); // people are tested as trunks, not as whole capsules
		}
	}
	return Q;
}

FVector FPFXReachGuard::Shoulder() const
{
	const ACharacter* O = Owner.Get();
	if (!O)
	{
		return FVector::ZeroVector;
	}
	const FVector Mid = O->GetActorLocation();
	const USkeletalMeshComponent* M = O->GetMesh();
	if (M && M->GetSkeletalMeshAsset())
	{
		for (const TCHAR* B : { TEXT("spine_03"), TEXT("neck_01") })
		{
			if (M->GetBoneIndex(B) != INDEX_NONE)
			{
				const FVector P = M->GetSocketLocation(B);
				return FVector(Mid.X, Mid.Y, P.Z); // the capsule's own axis is never inside a wall, a leaning chest can be
			}
		}
	}
	return Mid + FVector(0, 0, O->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() * 0.45f);
}

void FPFXReachGuard::Bodies(TArray<const ACharacter*>& Out, float Within) const
{
	const ACharacter* O = Owner.Get();
	if (!O)
	{
		return;
	}
	for (TActorIterator<ACharacter> It(O->GetWorld()); It; ++It)
	{
		if (*It != O && !It->IsHidden() && It->GetCapsuleComponent()->IsQueryCollisionEnabled()
			&& FVector::DistSquared(It->GetActorLocation(), O->GetActorLocation()) < FMath::Square(Within))
		{
			Out.Add(*It);
		}
	}
}

/** The trunk line of a body and how thick it is. */
static float PFXTrunk(const ACharacter* C, float Share, FVector& A, FVector& B)
{
	const UCapsuleComponent* K = C->GetCapsuleComponent();
	const float R = K->GetScaledCapsuleRadius(), H = K->GetScaledCapsuleHalfHeight();
	A = C->GetActorLocation() - FVector(0, 0, H - R);
	B = C->GetActorLocation() + FVector(0, 0, H - R * Share);
	return R * Share;
}

float FPFXReachGuard::Free(const FVector& From, const FVector& Dir, float Len, const TArray<const ACharacter*>& People, FVector* N) const
{
	const ACharacter* O = Owner.Get();
	if (!O || Len <= 0.f)
	{
		return Len;
	}
	float Best = Len;
	FHitResult H;
	const float R = Thick + Config.SkinCm;
	const FCollisionQueryParams Q = Params();
	bool bHit = O->GetWorld()->SweepSingleByChannel(H, From, From + Dir * Len, FQuat::Identity, Config.World, FCollisionShape::MakeSphere(R), Q);
	if (bHit && H.bStartPenetrating)
	{
		// the fist is right at a surface: that shuts the way into it, not the way along it
		bHit = O->GetWorld()->LineTraceSingleByChannel(H, From, From + Dir * (Len + R), Config.World, Q);
		H.Distance = FMath::Max(0.f, H.Distance - R);
	}
	if (bHit)
	{
		Best = H.bStartPenetrating ? 0.f : H.Distance;
		if (N)
		{
			*N = H.bStartPenetrating ? H.Normal : H.ImpactNormal;
		}
	}
	for (const ACharacter* C : People)
	{
		FVector A, B, On, In;
		const float T = PFXTrunk(C, Config.TrunkShare, A, B) + Thick;
		const bool bAim = C == Target.Get() && bSwinging;
		FMath::SegmentDistToSegmentSafe(From, From + Dir * Best, A, B, On, In);
		const float D = float(FVector::Dist(On, In));
		if (D < T)
		{
			const float In2 = FMath::Sqrt(T * T - D * D);
			const float At = FMath::Max(0.f, float((On - From) | Dir) - In2 + (bAim ? Config.ContactCm : -Config.SkinCm));
			if (At < Best)
			{
				Best = At;
				if (N)
				{
					*N = (On - In).GetSafeNormal();
				}
			}
		}
	}
	return Best;
}

float FPFXReachGuard::Over(const FVector& G, const FVector& Ax, float Lead, const TArray<const ACharacter*>& People, float& OutSlide, FVector* N) const
{
	const float Room = Hold == EPFXReachHold::Shaft ? Config.SlideForwardCm : 0.f;
	const float F = Free(G, Ax, Front + Lead + Room, People, N);
	const float B = Free(G, -Ax, Back + Room, People);
	const float Need = Front + Lead - F;   // must slide back this far for the tip to be clear (negative: room to spare)
	const float Can = B - Back;            // may slide back this far before the other end touches
	if (Hold == EPFXReachHold::Hilt)
	{
		OutSlide = 0.f;
		return FMath::Max(Need, -Can);
	}
	const float Lo = FMath::Max(Need, -Config.SlideForwardCm), Hi = FMath::Min(Can, FMath::Min(Config.SlideForwardCm, Front - Config.MinFrontCm));
	OutSlide = Lo <= Hi ? FMath::Clamp(0.f, Lo, Hi) : Hi;
	return Lo - Hi;
}

void FPFXReachGuard::Place(float Dt, const FTransform& Wanted)
{
	ACharacter* O = Owner.Get();
	UPrimitiveComponent* W = Weapon.Get();
	if (!O || !W || Dt <= 0.f)
	{
		return;
	}
	FVector G = Wanted.TransformPosition(GripL);
	const FVector Axis = Wanted.TransformVectorNoScale(AxisL).GetSafeNormal();
	TArray<const ACharacter*> People;
	Bodies(People, Front + Back + 200.f);
	// the raised hold belongs to the body: it turns with it
	const FQuat Body = O->GetActorQuat();
	Turn = Body * TurnL * Body.Inverse();

	// the arm itself: a hand on the far side of a wall is never fixed by turning the weapon. The body steps back, swept.
	{
		const FVector S = Shoulder();
		const FVector Arm = G - S;
		const float L = float(Arm.Size());
		FHitResult H;
		if (Config.bPushBody && L > 1.f && O->GetWorld()->SweepSingleByChannel(H, S, G, FQuat::Identity, Config.World, FCollisionShape::MakeSphere(Thick + Config.SkinCm), Params()) && !H.bStartPenetrating)
		{
			FVector N = H.ImpactNormal * FVector(1, 1, 0);
			if (N.Normalize())
			{
				const FVector Before = O->GetActorLocation();
				const float Deep = float((H.Location - G) | N) + 0.5f;
				// the speed he walks in with is taken off first, so holding the key never presses the hand in
				const float Max = Config.PushSpeed + FMath::Max(0.f, -float(O->GetVelocity() | N));
				O->AddActorWorldOffset(N * FMath::Min(FMath::Max(Deep, 0.f), Max * Dt), true);
				G += O->GetActorLocation() - Before;
			}
		}
	}

	if (bSwinging)
	{
		// a strike is never bent away: it lands on what is there. Swept between frames, so a fast blade never skips a thin post
		Turn = FQuat::Slerp(Turn, FQuat::Identity, FMath::Min(1.f, Dt * Config.SpeedIn));
		const FVector Ax = Turn.RotateVector(Axis), Tip = G + Ax * Front;
		if (!bHitWorld)
		{
			// the whole blade at steps so small that no post fits between two of them
			const FCollisionQueryParams Q = Params();
			const FCollisionShape Ball = FCollisionShape::MakeSphere(Thick);
			const FVector G0 = bHasLast ? LastGrip : G, Ax0 = bHasLast ? (LastTip - LastGrip).GetSafeNormal() : Ax;
			const FQuat Arc = FQuat::FindBetweenNormals(Ax0, Ax);
			const int32 Steps = FMath::Clamp(FMath::CeilToInt32(FVector::Dist(G0 + Ax0 * Front, Tip) / (Thick * 2.f + 3.f)), 1, 12);
			for (int32 I = 1; I <= Steps && !bHitWorld; ++I)
			{
				const float K = float(I) / Steps;
				const FVector Gk = FMath::Lerp(G0, G, K), Axk = FQuat::Slerp(FQuat::Identity, Arc, K).RotateVector(Ax0);
				FHitResult H;
				if (O->GetWorld()->SweepSingleByChannel(H, Gk, Gk + Axk * Front, FQuat::Identity, Config.World, Ball, Q))
				{
					bHitWorld = true;
					HitAt = H.ImpactPoint;
					HitN = H.ImpactNormal;
				}
				else
				{
					LastGrip = Gk; // the weapon stops here, right in front of what it hit
					LastTip = Gk + Axk * Front;
					bHasLast = true;
				}
			}
		}
		if (bHitWorld && bHasLast)
		{
			// the game stops the clip this frame; until it does, the weapon stays where it was last clear
			const FVector Ax0 = (LastTip - LastGrip).GetSafeNormal();
			const FQuat R = FQuat::FindBetweenNormals(Axis, Ax0);
			W->SetWorldLocationAndRotation(LastGrip - R.RotateVector(Wanted.TransformVector(GripL)), R * Wanted.GetRotation());
		}
		else
		{
			float SlideNow = 0.f;
			Over(G, Ax, 0.f, People, SlideNow);
			Slide = SlideNow;
			W->SetWorldLocationAndRotation(G - Ax * Slide - Turn.RotateVector(Wanted.TransformVector(GripL)), Turn * Wanted.GetRotation());
			LastGrip = G;
			LastTip = Tip;
			bHasLast = true;
		}
	}
	else
	{
		bHitWorld = false;
		const float Lead = FMath::Clamp(float(O->GetVelocity() | Axis) * Config.LookAheadSeconds, 0.f, 60.f);
		const FQuat Was = Turn;
		FQuat Goal = FQuat::Identity;
		FVector N = FVector::UpVector;
		float Need = 0.f;
		HoldT -= Dt;
		// turning on the spot is seen early too: where the weapon points a tenth of a second from now
		const float Yaw0 = O->GetActorRotation().Yaw;
		const float Rate = FMath::Clamp(FMath::FindDeltaAngleDegrees(LastYaw, Yaw0) / Dt * Config.LookAheadSeconds, -60.f, 60.f);
		LastYaw = Yaw0;
		const FQuat Soon(FVector::UpVector, FMath::DegreesToRadians(Rate));
		auto Tight = [&](const FVector& Ax, FVector* Nrm)
		{
			float A = Over(G, Ax, Lead, People, Need, Nrm);
			if (A <= 0.f && FMath::Abs(Rate) > 5.f)
			{
				A = FMath::Max(Over(G, FQuat::Slerp(FQuat::Identity, Soon, 0.5f).RotateVector(Ax), 0.f, People, Need, Nrm), Over(G, Soon.RotateVector(Ax), 0.f, People, Need, Nrm));
			}
			return A;
		};
		const bool bFree = Tight(Axis, &N) <= 0.f;
		if (!bFree)
		{
			HoldT = Config.HoldSeconds;
			const FVector Now = Was.RotateVector(Axis);
			float Least = Tight(Now, nullptr), Near = -2.f;
			Goal = Was;
			bool bFound = false;
			if (Least > 0.f || Was.AngularDistance(FQuat::Identity) < 0.02f)
			{
				// along the wall and up first, the way a person lifts it; then the free lean nearest to how it is held now
				FVector Along = Axis - N * (Axis | N);
				Along.Z = FMath::Max(double(Along.Z), 0.0) + 0.6;
				Along.Normalize();
				Least = 1e9f;
				for (int32 K = 1; K <= 10 && !bFound; ++K)
				{
					const FVector Try = (K <= 5 ? FMath::Lerp(Axis, Along, K / 5.0) : FMath::Lerp(Along, FVector::UpVector, (K - 5) / 5.0)).GetSafeNormal();
					const float Out = Tight(Try, nullptr);
					if (Out < Least)
					{
						Least = Out;
						Goal = FQuat::FindBetweenNormals(Axis, Try);
						bFound = Out <= 0.f;
					}
				}
				if (!bFound)
				{
					const FVector Hip = O->GetActorLocation(), Head = Hip + FVector(0, 0, O->GetCapsuleComponent()->GetScaledCapsuleHalfHeight());
					const float Yaw = O->GetActorRotation().Yaw;
					for (int32 P = -2; P <= 5; ++P)
					{
						for (int32 A = 0; A < 12; ++A)
						{
							const FVector Try = FRotator(15.f * P, Yaw + 30.f * A, 0.f).Vector();
							const float Close = float(Try | Now);
							FVector On, In;
							FMath::SegmentDistToSegmentSafe(G - Try * Back, G + Try * Front, Hip, Head, On, In);
							if (Close <= Near || FVector::Dist(On, In) < 14.f || Over(G, Try, 0.f, People, Need) > 0.f)
							{
								continue;
							}
							Near = Close;
							Goal = FQuat::FindBetweenNormals(Axis, Try);
							bFound = true;
						}
					}
				}
			}
			Turn = FQuat::Slerp(Was, Goal, FMath::Min(1.f, Dt * Config.SpeedIn));
		}
		else if (HoldT > 0.f && Over(G, Was.RotateVector(Axis), 0.f, People, Need) <= 0.f)
		{
			Turn = Goal = Was;
		}
		else
		{
			Turn = FQuat::Slerp(Was, FQuat::Identity, FMath::Min(1.f, Dt * Config.SpeedOut));
		}
		// the last word is geometry, never a blend: still touching, it goes straight for the free hold
		if (Over(G, Turn.RotateVector(Axis), 0.f, People, Need) > 0.f)
		{
			const float Far = FMath::RadiansToDegrees(float(Was.AngularDistance(Goal)));
			Turn = FQuat::Slerp(Was, Goal, Far > 0.1f ? FMath::Min(1.f, Config.MaxTurnPerSecond * Dt / Far) : 1.f);
			if (Over(G, Turn.RotateVector(Axis), 0.f, People, Need) > 0.f)
			{
				// the clip whipped the weapon round in one frame: it stays the way it was shown, or takes the free hold at once
				const FVector Shown = Body.RotateVector(ShownL);
				if (bHasLast && Over(G, Shown, 0.f, People, Need) <= 0.f)
				{
					Turn = FQuat::FindBetweenNormals(Axis, Shown);
				}
				else if (Over(G, Goal.RotateVector(Axis), 0.f, People, Need) <= 0.f)
				{
					Turn = Goal;
				}
			}
		}
		const FVector Ax = Turn.RotateVector(Axis);
		const float Out = Over(G, Ax, 0.f, People, Need);
		const float Eased = FMath::FInterpTo(Slide, Need, Dt, 9.f);
		// eased inside the clear span, at once to its edge
		Slide = Hold == EPFXReachHold::Hilt ? 0.f : Out > 0.f ? Need : Need > 0.f ? FMath::Max(Need, Eased) : Need < 0.f ? FMath::Min(Need, Eased) : Eased;
		if (Hold == EPFXReachHold::Shaft && Need == 0.f && !FMath::IsNearlyZero(Slide))
		{
			const float Can = Free(G, Slide > 0.f ? -Ax : Ax, (Slide > 0.f ? Back : Front) + FMath::Abs(Slide), People) - (Slide > 0.f ? Back : Front);
			Slide = FMath::Sign(Slide) * FMath::Min(FMath::Abs(Slide), FMath::Max(0.f, Can));
		}
		W->SetWorldLocationAndRotation(G - Ax * Slide - Turn.RotateVector(Wanted.TransformVector(GripL)), Turn * Wanted.GetRotation());
		LastGrip = G;
		LastTip = G + Ax * Front;
		bHasLast = true;
	}

	TurnL = Body.Inverse() * Turn * Body;
	ShownL = Body.UnrotateVector((LastTip - LastGrip).GetSafeNormal());

	FString What;
	const float InW = InsideWorld(&What);
	Watch(TEXT("weapon-clip"), InW, 2.f, What, BadWorld);
	const float InB = InsideBodies(&What);
	Watch(TEXT("weapon-body"), InB, Config.ContactCm + 1.f, What, BadBody);
	const float InA = ArmInside(&What);
	Watch(TEXT("arm-clip"), InA, 2.f, What, BadArm);
}

bool FPFXReachGuard::HitWorld(FVector* At, FVector* Normal) const
{
	if (bHitWorld)
	{
		if (At)
		{
			*At = HitAt;
		}
		if (Normal)
		{
			*Normal = HitN;
		}
	}
	return bHitWorld;
}

float FPFXReachGuard::InsideWorld(FString* What) const
{
	const ACharacter* O = Owner.Get();
	const UPrimitiveComponent* W = Weapon.Get();
	if (!O || !W || !W->IsVisible())
	{
		return 0.f;
	}
	const FTransform T = W->GetComponentTransform();
	const FVector Ax = T.TransformVectorNoScale(AxisL).GetSafeNormal(), Fist = T.TransformPosition(GripL) + Ax * Slide;
	const FVector Ends[2] = { T.TransformPosition(GripL) + Ax * Front, T.TransformPosition(GripL) - Ax * Back };
	float Deep = 0.f;
	const FCollisionQueryParams Q = Params();
	for (int32 I = 0; I < 2; ++I)
	{
		FHitResult H;
		if (O->GetWorld()->LineTraceSingleByChannel(H, Fist, Ends[I], Config.World, Q))
		{
			const float In = float(FVector::Dist(H.ImpactPoint, Ends[I]));
			if (In > Deep)
			{
				Deep = In;
				if (What)
				{
					*What = FString::Printf(TEXT("%s in %s"), I ? TEXT("back end") : TEXT("tip"), *GetNameSafe(H.GetActor()));
				}
			}
		}
	}
	return Deep;
}

float FPFXReachGuard::InsideBodies(FString* What) const
{
	const UPrimitiveComponent* W = Weapon.Get();
	if (!W || !W->IsVisible())
	{
		return 0.f;
	}
	TArray<const ACharacter*> People;
	Bodies(People, Front + Back + 200.f);
	const FTransform T = W->GetComponentTransform();
	const FVector Ax = T.TransformVectorNoScale(AxisL).GetSafeNormal(), G = T.TransformPosition(GripL);
	float Deep = 0.f;
	for (const ACharacter* C : People)
	{
		FVector A, B, On, In;
		const float R = PFXTrunk(C, Config.TrunkShare, A, B);
		FMath::SegmentDistToSegmentSafe(G - Ax * Back, G + Ax * Front, A, B, On, In);
		const float D = R - float(FVector::Dist(On, In));
		if (D > Deep)
		{
			Deep = D;
			if (What)
			{
				*What = GetNameSafe(C);
			}
		}
	}
	return Deep;
}

float FPFXReachGuard::ArmInside(FString* What) const
{
	const ACharacter* O = Owner.Get();
	if (!O)
	{
		return 0.f;
	}
	const FVector S = Shoulder();
	const FCollisionQueryParams Q = Params();
	float Deep = 0.f;
	auto Test = [&](const FVector& P, const TCHAR* Name)
	{
		FHitResult H;
		if (O->GetWorld()->LineTraceSingleByChannel(H, S, P, Config.World, Q))
		{
			const float In = float(FVector::Dist(H.ImpactPoint, P));
			if (In > Deep)
			{
				Deep = In;
				if (What)
				{
					*What = FString::Printf(TEXT("%s in %s"), Name, *GetNameSafe(H.GetActor()));
				}
			}
		}
	};
	const USkeletalMeshComponent* M = O->GetMesh();
	if (M && M->GetSkeletalMeshAsset())
	{
		for (const TCHAR* B : { TEXT("hand_l"), TEXT("hand_r"), TEXT("lowerarm_l"), TEXT("lowerarm_r") })
		{
			if (M->GetBoneIndex(B) != INDEX_NONE)
			{
				Test(M->GetSocketLocation(B), B);
			}
		}
	}
	else if (bHasLast)
	{
		Test(LastGrip, TEXT("hand"));
	}
	return Deep;
}

void FPFXReachGuard::Watch(const TCHAR* Name, float Cm, float Limit, const FString& What, int32& Bad) const
{
	Bad = Cm > Limit ? Bad + 1 : 0;
	if (Bad == 3)
	{
		UE_LOG(LogPFXReachGuard, Error, TEXT("QA-VIOLATION %s %s: %s %.0f cm"), Name, *Who, *What, Cm);
	}
}

bool FPFXReachGuard::HasRoom(const FPFXMoveRoom& Move, const FVector& Dir) const
{
	const ACharacter* O = Owner.Get();
	const FVector F = Dir.GetSafeNormal2D();
	if (!O || F.IsZero())
	{
		return true;
	}
	const FVector From = Shoulder() - FVector(0, 0, 15.f);
	const FCollisionQueryParams Q = Params();
	const FCollisionShape Ball = FCollisionShape::MakeSphere(Move.ThickCm);
	FHitResult H;
	auto Lane = [&](const FVector& To) { return !O->GetWorld()->SweepSingleByChannel(H, From, To, FQuat::Identity, Config.World, Ball, Q); };
	const int32 Side = FMath::CeilToInt32(Move.ArcDeg * 0.5f / 15.f); // a lane every 15 degrees
	for (int32 I = -Side; I <= Side; ++I)
	{
		const float Yaw = Side ? Move.ArcDeg * 0.5f * I / Side : 0.f;
		if (!Lane(From + F.RotateAngleAxis(Yaw, FVector::UpVector) * Move.Reach))
		{
			return false;
		}
	}
	if (Move.Up > 0.f)
	{
		for (int32 I = 0; I <= 5; ++I) // from straight up over to the front
		{
			const float P = HALF_PI * (1.f - I / 6.f);
			if (!Lane(From + F * (FMath::Cos(P) * Move.Reach) + FVector(0, 0, FMath::Sin(P) * Move.Up)))
			{
				return false;
			}
		}
	}
	return true;
}

int32 FPFXReachGuard::PickMove(const TArray<FPFXMoveRoom>& Moves, const FVector& Dir) const
{
	for (int32 I = 0; I < Moves.Num(); ++I)
	{
		if (HasRoom(Moves[I], Dir))
		{
			return I;
		}
	}
	return INDEX_NONE;
}

float FPFXReachGuard::SafeTravel(const FVector& Dir, float Wanted, bool bThroughBodies) const
{
	const ACharacter* O = Owner.Get();
	const FVector D = Dir.GetSafeNormal();
	if (!O || D.IsZero() || Wanted <= 0.f)
	{
		return 0.f;
	}
	const UCapsuleComponent* K = O->GetCapsuleComponent();
	const float R = K->GetScaledCapsuleRadius(), HH = K->GetScaledCapsuleHalfHeight();
	const FVector P = O->GetActorLocation();
	float Go = Wanted;
	// low steps are walked over, so the shape starts a step's height up
	const float Lift = FMath::Abs(D.Z) < 0.3f ? 20.f : 0.f;
	FHitResult H;
	FCollisionQueryParams Q = Params();
	Q.bTraceComplex = false;
	if (O->GetWorld()->SweepSingleByChannel(H, P + FVector(0, 0, Lift), P + FVector(0, 0, Lift) + D * Wanted, FQuat::Identity, Config.World, FCollisionShape::MakeCapsule(R, HH - Lift - 1.f), Q))
	{
		Go = H.bStartPenetrating ? 0.f : FMath::Max(0.f, H.Distance - Config.SkinCm);
	}
	TArray<const ACharacter*> People;
	Bodies(People, Wanted + 400.f);
	struct FSpan { float In, Out; };
	TArray<FSpan> Spans;
	for (const ACharacter* C : People)
	{
		const UCapsuleComponent* CK = C->GetCapsuleComponent();
		const FVector To = C->GetActorLocation() - P;
		if (FMath::Abs(To.Z) > HH + CK->GetScaledCapsuleHalfHeight())
		{
			continue;
		}
		const FVector2D F2(D.X, D.Y), T2(To.X, To.Y);
		const float Gap = R + CK->GetScaledCapsuleRadius() + Config.BodyGapCm;
		const float On = float(T2 | F2), Off2 = float(T2.SizeSquared()) - On * On;
		if (Off2 >= Gap * Gap || On <= 0.f)
		{
			continue; // beside or behind
		}
		const float Half = FMath::Sqrt(Gap * Gap - Off2);
		Spans.Add({ On - Half, On + Half });
	}
	if (!bThroughBodies)
	{
		for (const FSpan& S : Spans)
		{
			Go = FMath::Min(Go, FMath::Max(0.f, S.In));
		}
		return Go;
	}
	// past people: the end point must be free. Go a little further if there is room, else stop in front of them
	const float Wall = Go < Wanted ? Go : Wanted * 1.35f;
	Spans.Sort([](const FSpan& A, const FSpan& B) { return A.In < B.In; });
	float End = Go;
	for (const FSpan& S : Spans)
	{
		if (End > S.In && End < S.Out)
		{
			End = S.Out;
		}
	}
	if (End > Go)
	{
		FHitResult H2;
		const bool bClear = End <= Wall && !O->GetWorld()->SweepSingleByChannel(H2, P + FVector(0, 0, Lift), P + FVector(0, 0, Lift) + D * End, FQuat::Identity, Config.World, FCollisionShape::MakeCapsule(R, HH - Lift - 1.f), Q);
		if (bClear)
		{
			return End;
		}
		End = Go;
		for (int32 I = Spans.Num() - 1; I >= 0; --I)
		{
			if (End > Spans[I].In && End < Spans[I].Out)
			{
				End = FMath::Max(0.f, Spans[I].In);
			}
		}
	}
	return End;
}
