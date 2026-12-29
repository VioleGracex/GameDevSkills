using UnityEngine;

namespace Ref2Game
{
    public enum ReactivePropType
    {
        PlantSway,       // Plants / grass rooted at base, bends when walked through
        HangingPendulum, // Lamps / signs / banners pinned at top, swings when bumped
        PlatformDip      // Planks / bridges dip when jumped upon
    }

    /// <summary>
    /// Reactive World Object with 2nd-order damped spring physics.
    /// Responds to actor collisions, jumps, and ambient wind.
    /// </summary>
    public class Ref2GameReactiveProp : MonoBehaviour
    {
        [Header("Type & Response")]
        public ReactivePropType propType = ReactivePropType.PlantSway;
        public float maxDisplacement = 35f; // degrees or units
        public float springFrequency = 14f;
        public float dampingRatio = 0.55f;

        [Header("Wind Ambience")]
        public float ambientWindStrength = 3f;
        public float windFrequency = 1.2f;

        [Header("Visual Transform Hook")]
        public Transform visualTransform;

        private float _currentVal = 0f;
        private float _targetVal = 0f;
        private float _velocity = 0f;
        private float _windPhaseOffset;

        private void Awake()
        {
            if (visualTransform == null) visualTransform = transform;
            _windPhaseOffset = Random.Range(0f, 100f);
        }

        private void OnTriggerEnter2D(Collider2D other)
        {
            ApplyPush(other);
        }

        private void OnTriggerStay2D(Collider2D other)
        {
            if (propType == ReactivePropType.PlantSway)
            {
                ApplyPush(other);
            }
        }

        private void ApplyPush(Collider2D other)
        {
            var rb = other.attachedRigidbody;
            float pushDir = 1f;
            float speed = 5f;

            if (rb != null)
            {
#if UNITY_6000_0_OR_NEWER
                Vector2 v = rb.linearVelocity;
#else
                Vector2 v = rb.velocity;
#endif
                speed = v.magnitude;
                if (Mathf.Abs(v.x) > 0.05f) pushDir = Mathf.Sign(v.x);
                else pushDir = Mathf.Sign(other.transform.position.x - transform.position.x);
            }

            float impulse = Mathf.Clamp(speed * 4f, 5f, maxDisplacement) * pushDir;
            _velocity += impulse * 8f * Time.deltaTime;
        }

        private void Update()
        {
            float dt = Time.deltaTime;

            // Wind modulation
            float windLean = Mathf.Sin(Time.time * windFrequency + _windPhaseOffset) * ambientWindStrength;
            _targetVal = windLean;

            // Spring integration
            float f = springFrequency;
            float z = dampingRatio;
            float k = (2f * Mathf.PI * f) * (2f * Mathf.PI * f);
            float c = 2f * z * (2f * Mathf.PI * f);

            float force = k * (_targetVal - _currentVal) - c * _velocity;
            _velocity += force * dt;
            _currentVal += _velocity * dt;

            // Apply to visual transform
            switch (propType)
            {
                case ReactivePropType.PlantSway:
                case ReactivePropType.HangingPendulum:
                    visualTransform.localRotation = Quaternion.Euler(0f, 0f, _currentVal);
                    break;
                case ReactivePropType.PlatformDip:
                    visualTransform.localPosition = new Vector3(0f, -Mathf.Abs(_currentVal) * 0.01f, 0f);
                    break;
            }
        }
    }
}
