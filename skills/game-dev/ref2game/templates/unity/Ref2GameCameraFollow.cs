using UnityEngine;

namespace Ref2Game
{
    /// <summary>
    /// Smooth camera follow with forward focus lead, bounds clamping, and trauma-based shake.
    /// </summary>
    public class Ref2GameCameraFollow : MonoBehaviour
    {
        public static Ref2GameCameraFollow Instance { get; private set; }

        [Header("Target & Following")]
        public Transform target;
        public Vector2 offset = new Vector2(0f, 1.2f);
        public float smoothSpeed = 8f;
        public float forwardLeadDistance = 1.5f;

        [Header("Boundary Clamps (Optional)")]
        public bool useBounds = false;
        public Vector2 minBounds = new Vector2(-50f, -10f);
        public Vector2 maxBounds = new Vector2(50f, 20f);

        [Header("Trauma Shake (Eiserloh Model)")]
        [Range(0f, 1f)]
        public float trauma = 0f;
        public float traumaDecay = 1.6f;
        public float maxShakeAngle = 4f;
        public Vector2 maxShakeOffset = new Vector2(0.35f, 0.35f);

        private Vector3 _currentVelocity;
        private float _lastTargetFacing = 1f;
        private float _timeCounter = 0f;

        private void Awake()
        {
            Instance = this;
        }

        public void AddTrauma(float amount)
        {
            trauma = Mathf.Clamp01(trauma + amount);
        }

        private void LateUpdate()
        {
            if (target == null) return;

            // Determine target facing based on velocity or local scale
            var rb = target.GetComponent<Rigidbody2D>();
            if (rb != null)
            {
#if UNITY_6000_0_OR_NEWER
                float vx = rb.linearVelocity.x;
#else
                float vx = rb.velocity.x;
#endif
                if (Mathf.Abs(vx) > 0.1f)
                {
                    _lastTargetFacing = Mathf.Sign(vx);
                }
            }

            // Forward focus
            Vector2 desiredPos2D = (Vector2)target.position + offset + new Vector2(_lastTargetFacing * forwardLeadDistance, 0f);

            if (useBounds)
            {
                desiredPos2D.x = Mathf.Clamp(desiredPos2D.x, minBounds.x, maxBounds.x);
                desiredPos2D.y = Mathf.Clamp(desiredPos2D.y, minBounds.y, maxBounds.y);
            }

            Vector3 targetPos = new Vector3(desiredPos2D.x, desiredPos2D.y, transform.position.z);
            Vector3 smoothedPos = Vector3.SmoothDamp(transform.position, targetPos, ref _currentVelocity, 1f / smoothSpeed);

            // Compute trauma shake
            Vector3 shakeOffset = Vector3.zero;
            float shakeRotation = 0f;

            if (trauma > 0.001f)
            {
                _timeCounter += Time.unscaledDeltaTime * 25f;
                float shakeStrength = trauma * trauma; // Quadratic decay

                float shakeX = (Mathf.PerlinNoise(_timeCounter, 0.1f) * 2f - 1f) * maxShakeOffset.x * shakeStrength;
                float shakeY = (Mathf.PerlinNoise(0.2f, _timeCounter) * 2f - 1f) * maxShakeOffset.y * shakeStrength;
                shakeOffset = new Vector3(shakeX, shakeY, 0f);

                shakeRotation = (Mathf.PerlinNoise(_timeCounter, _timeCounter) * 2f - 1f) * maxShakeAngle * shakeStrength;

                trauma = Mathf.Max(0f, trauma - traumaDecay * Time.unscaledDeltaTime);
            }

            transform.position = smoothedPos + shakeOffset;
            transform.rotation = Quaternion.Euler(0f, 0f, shakeRotation);
        }
    }
}
