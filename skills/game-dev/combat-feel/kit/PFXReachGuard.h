// Third-person reach guard: long weapons, stretched arms, lunges, dashes and rolls never end up inside walls or bodies.
// Shared kit: edit the copy in _shared/ReachGuard only, then re-stamp. See README.md there.
#pragma once

#include "CoreMinimal.h"
#include "Engine/EngineTypes.h"

class ACharacter;
class APawn;
class UPrimitiveComponent;
struct FCollisionQueryParams;

/** How the hand holds it. */
enum class EPFXReachHold : uint8
{
	Shaft, // spear, staff, halberd, rifle: slides through the fists, and turns when sliding is not enough
	Hilt,  // sword, axe, club, torch: the grip never moves in the hand, it only turns
};

/** The room one attack or move needs, measured from the clip with _tools/clip_room.py plus the weapon's length. */
struct PFX_API FPFXMoveRoom
{
	FName Name;
	float Reach = 200.f;    // forward from the middle of the body
	float ArcDeg = 0.f;     // 0: a thrust. 180: a full side swing
	float Up = 0.f;         // over the body's middle: overhead chops and jumps
	float ThickCm = 8.f;    // half thickness of the swept lane
};

struct PFX_API FPFXReachGuardConfig
{
	float SkinCm = 3.f;            // free gap kept to any surface
	float LookAheadSeconds = 0.1f; // starts moving as if the body had already gone this much further
	float HoldSeconds = 0.35f;     // keeps the raised hold this long after the wall is gone: fast taps never drop it again
	float SpeedIn = 14.f;
	float SpeedOut = 7.f;
	float MaxTurnPerSecond = 1100.f; // degrees, only while it would touch: about 18 a frame at 60 fps
	float SlideForwardCm = 45.f;   // Shaft: how far it may slide either way through the fists
	float MinFrontCm = 25.f;       // Shaft: this much always stays in front of the fist
	float TrunkShare = 0.62f;      // a body's trunk is this share of its capsule radius
	float ContactCm = 5.f;         // how deep a blow may go into its own target
	float BodyGapCm = 10.f;        // free gap between two capsules after a dash or lunge
	float PushSpeed = 360.f;       // cm/s: how fast the body steps back when the arm itself reaches into something
	bool bPushBody = true;
	ECollisionChannel World = ECC_Visibility;
	bool bTraceComplex = true;     // the drawn triangles
};

class PFX_API FPFXReachGuard
{
public:
	FPFXReachGuardConfig Config;

	void Init(ACharacter* InOwner, const TCHAR* InWho);
	/** Grip and Axis in the weapon's own space; Axis points to the tip. Lengths come from the real mesh. */
	void SetWeapon(UPrimitiveComponent* InWeapon, const FVector& GripLocal, const FVector& AxisLocal, EPFXReachHold InHold);
	void ClearWeapon();
	/** Respawn, teleport, weapon swap. */
	void Reset();

	/** Ask before an attack starts. */
	bool HasRoom(const FPFXMoveRoom& Move, const FVector& Dir) const;
	/** The first move that fits, in your order of preference (swing, then thrust, then short jab). INDEX_NONE: play the "no room" shove. */
	int32 PickMove(const TArray<FPFXMoveRoom>& Moves, const FVector& Dir) const;

	/** Ask before a dash, lunge, leap or roll. Gives the distance the body may travel.
	 *  bThroughBodies: a roll that passes people. It then never ENDS inside one: it goes past them, or stops short. */
	float SafeTravel(const FVector& Dir, float Wanted, bool bThroughBodies = false) const;

	/** The opponent this blow is meant for: it may go ContactCm into them. Pass null when the blow ends. */
	void SetTarget(const APawn* InTarget) { Target = InTarget; }
	/** During the strike the hold is not turned away: a wall stops the blow (see HitWorld). */
	void SetSwinging(bool bOn) { bSwinging = bOn; if (!bOn) { bHitWorld = false; } }

	/** Every frame, after the pose: where the hand puts the weapon. Places it there or in the nearest free hold. */
	void Place(float Dt, const FTransform& Wanted);

	/** True from the frame the blow met something solid. Stop the attack clip and play the recoil, sound and sparks at At. */
	bool HitWorld(FVector* At = nullptr, FVector* Normal = nullptr) const;
	/** Turn the hand bone by this (world space) so the fist stays closed on the turned weapon. */
	FQuat HandTurn() const { return Turn; }
	/** Shaft: how far it slid back through the fists. The other hand stays on its own spot. */
	float SlideBack() const { return Slide; }
	/** Held out of the normal pose now: no attack that needs the tip in front. */
	bool IsBlocked() const { return Turn.AngularDistance(FQuat::Identity) > 0.4f; }

	/** How deep the weapon is as shown now, in cm. */
	float InsideWorld(FString* What = nullptr) const;
	float InsideBodies(FString* What = nullptr) const;
	float ArmInside(FString* What = nullptr) const;

private:
	TWeakObjectPtr<ACharacter> Owner;
	TWeakObjectPtr<UPrimitiveComponent> Weapon;
	TWeakObjectPtr<const APawn> Target;
	FString Who;
	EPFXReachHold Hold = EPFXReachHold::Hilt;
	FVector GripL = FVector::ZeroVector, AxisL = FVector::ForwardVector;
	float Front = 0.f, Back = 0.f, Thick = 2.f;
	FQuat Turn = FQuat::Identity, TurnL = FQuat::Identity; // world, and the same in body space
	float Slide = 0.f, HoldT = 0.f, LastYaw = 0.f;
	bool bSwinging = false, bHitWorld = false, bHasLast = false;
	FVector HitAt = FVector::ZeroVector, HitN = FVector::UpVector, LastGrip = FVector::ZeroVector, LastTip = FVector::ZeroVector, ShownL = FVector::ForwardVector;
	int32 BadWorld = 0, BadBody = 0, BadArm = 0;

	FCollisionQueryParams Params() const;
	FVector Shoulder() const;
	void Bodies(TArray<const ACharacter*>& Out, float Within) const;
	/** Free length from From along Dir, up to Len: world and trunks. */
	float Free(const FVector& From, const FVector& Dir, float Len, const TArray<const ACharacter*>& People, FVector* N = nullptr) const;
	/** 0 or less: it fits. OutSlide: the slide that does it. */
	float Over(const FVector& G, const FVector& Ax, float Lead, const TArray<const ACharacter*>& People, float& OutSlide, FVector* N = nullptr) const;
	void Watch(const TCHAR* Name, float Cm, float Limit, const FString& What, int32& Bad) const;
};
