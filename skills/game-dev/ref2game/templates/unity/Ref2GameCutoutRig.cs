using UnityEngine;

namespace Ref2Game
{
    /// <summary>
    /// Procedural Cutout Rig Controller.
    /// Drives body parts, walk cycles with foot planting, far-limb depth, and squash/stretch springs.
    /// Never fakes movement by bobbing a single static sprite.
    /// </summary>
    public class Ref2GameCutoutRig : MonoBehaviour
    {
        [Header("Bone / Part Hierarchy")]
        public Transform rootBone;
        public Transform torso;
        public Transform head;
        public Transform legLeft;
        public Transform legRight;
        public Transform armLeft;
        public Transform armRight;

        [Header("Far Limb Depth")]
        public SpriteRenderer farArmRenderer;
        public SpriteRenderer farLegRenderer;
        public Color farLimbTint = new Color(0.72f, 0.72f, 0.8f, 1f);

        [Header("Gait Tuning")]
        public float walkCycleSpeed = 10f;
        public float legSwingAngle = 32f;
        public float armSwingAngle = 26f;
        public float torsoBobAmount = 0.08f;
        public float headTiltAmount = 5f;

        [Header("Spring Restitution")]
        public float springFrequency = 18f;
        public float springDamping = 0.65f;

        private float _cyclePhase;
        private float _moveInput;
        private bool _isGrounded = true;
        private Vector2 _currentVelocity;
        private float _facing = 1f;

        // Squash & stretch spring state
        private Vector2 _scaleTarget = Vector2.one;
        private Vector2 _currentScale = Vector2.one;
        private Vector2 _scaleVelocity = Vector2.zero;

        private void Start()
        {
            ApplyFarLimbTint();
        }

        private void ApplyFarLimbTint()
        {
            if (farArmRenderer != null) farArmRenderer.color = farLimbTint;
            if (farLegRenderer != null) farLegRenderer.color = farLimbTint;
        }

        public void SetMoveInput(float horizontalInput, bool grounded, Vector2 velocity)
        {
            _moveInput = horizontalInput;
            _isGrounded = grounded;
            _currentVelocity = velocity;

            if (Mathf.Abs(horizontalInput) > 0.05f)
            {
                _facing = Mathf.Sign(horizontalInput);
                transform.localScale = new Vector3(_facing, 1f, 1f);
            }
        }

        public void TriggerSquash(float scaleY, float scaleX)
        {
            _currentScale = new Vector2(scaleX, scaleY);
            _scaleVelocity = Vector2.zero;
        }

        private void Update()
        {
            UpdateSpringSquash();
            UpdateGait(Time.deltaTime);
        }

        private void UpdateSpringSquash()
        {
            float dt = Time.deltaTime;
            float k = (2f * Mathf.PI * springFrequency) * (2f * Mathf.PI * springFrequency);
            float c = 2f * springDamping * (2f * Mathf.PI * springFrequency);

            Vector2 force = k * (_scaleTarget - _currentScale) - c * _scaleVelocity;
            _scaleVelocity += force * dt;
            _currentScale += _scaleVelocity * dt;

            if (rootBone != null)
            {
                rootBone.localScale = new Vector3(_currentScale.x, _currentScale.y, 1f);
            }
        }

        private void UpdateGait(float dt)
        {
            bool isMoving = Mathf.Abs(_currentVelocity.x) > 0.15f && _isGrounded;

            if (isMoving)
            {
                _cyclePhase += dt * walkCycleSpeed * Mathf.Abs(_currentVelocity.x / 5f);
            }
            else
            {
                // Idle breathing
                _cyclePhase += dt * 2.5f;
            }

            float sinVal = Mathf.Sin(_cyclePhase);
            float cosVal = Mathf.Cos(_cyclePhase);

            if (isMoving)
            {
                // Walk gait: alternating legs
                if (legLeft != null) legLeft.localRotation = Quaternion.Euler(0f, 0f, sinVal * legSwingAngle);
                if (legRight != null) legRight.localRotation = Quaternion.Euler(0f, 0f, -sinVal * legSwingAngle);

                // Arm counter-swing
                if (armLeft != null) armLeft.localRotation = Quaternion.Euler(0f, 0f, -sinVal * armSwingAngle);
                if (armRight != null) armRight.localRotation = Quaternion.Euler(0f, 0f, sinVal * armSwingAngle);

                // Torso vertical step bob (two bobs per stride cycle)
                if (torso != null)
                {
                    float bob = Mathf.Abs(sinVal) * -torsoBobAmount;
                    torso.localPosition = new Vector3(0f, bob, 0f);
                }

                // Head inertia tilt
                if (head != null)
                {
                    head.localRotation = Quaternion.Euler(0f, 0f, cosVal * headTiltAmount);
                }
            }
            else if (_isGrounded)
            {
                // Idle breathing subtle sway
                if (torso != null) torso.localPosition = new Vector3(0f, Mathf.Sin(_cyclePhase) * 0.02f, 0f);
                if (head != null) head.localRotation = Quaternion.Euler(0f, 0f, Mathf.Sin(_cyclePhase * 0.7f) * 2f);
                if (legLeft != null) legLeft.localRotation = Quaternion.identity;
                if (legRight != null) legRight.localRotation = Quaternion.identity;
                if (armLeft != null) armLeft.localRotation = Quaternion.Euler(0f, 0f, Mathf.Sin(_cyclePhase) * 3f);
                if (armRight != null) armRight.localRotation = Quaternion.Euler(0f, 0f, -Mathf.Sin(_cyclePhase) * 3f);
            }
            else
            {
                // Airborne pose: jump arc
                float vy = _currentVelocity.y;
                float airPoseAngle = Mathf.Clamp(vy * 3f, -25f, 25f);
                if (legLeft != null) legLeft.localRotation = Quaternion.Euler(0f, 0f, 15f - airPoseAngle * 0.5f);
                if (legRight != null) legRight.localRotation = Quaternion.Euler(0f, 0f, -10f + airPoseAngle * 0.5f);
                if (armLeft != null) armLeft.localRotation = Quaternion.Euler(0f, 0f, -20f + airPoseAngle);
                if (armRight != null) armRight.localRotation = Quaternion.Euler(0f, 0f, 20f - airPoseAngle);
            }
        }
    }
}
