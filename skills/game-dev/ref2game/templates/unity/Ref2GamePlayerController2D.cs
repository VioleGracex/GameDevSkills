using UnityEngine;

namespace Ref2Game
{
    /// <summary>
    /// Tight 2D Character Controller with precision game-feel mechanics:
    /// Coyote time, jump buffering, variable jump height, apex hang, and squash/stretch.
    /// </summary>
    [RequireComponent(typeof(Rigidbody2D), typeof(Collider2D))]
    public class Ref2GamePlayerController2D : MonoBehaviour
    {
        [Header("Movement")]
        public float moveSpeed = 9f;
        public float acceleration = 65f;
        public float deceleration = 50f;

        [Header("Jump Tuning")]
        public float jumpHeight = 3.8f;
        public float timeToApex = 0.38f;
        public float fallMultiplier = 1.6f;
        public float lowJumpMultiplier = 2.2f;
        public float apexHangThreshold = 1.2f;
        public float apexHangGravityMult = 0.5f;

        [Header("Forgiveness")]
        public float coyoteTime = 0.12f;
        public float jumpBufferTime = 0.12f;

        [Header("Ground Check")]
        public Transform groundCheck;
        public float groundCheckRadius = 0.22f;
        public LayerMask groundLayer;

        [Header("Visual Rig Hook")]
        public Ref2GameCutoutRig characterRig;

        private Rigidbody2D _rb;
        private float _moveInput;
        private bool _isGrounded;
        private float _coyoteCounter;
        private float _bufferCounter;
        private float _gravityNormal;
        private float _initialJumpVelocity;

        private void Awake()
        {
            _rb = GetComponent<Rigidbody2D>();
            RecalculateJumpConstants();
        }

        private void OnValidate()
        {
            RecalculateJumpConstants();
        }

        private void RecalculateJumpConstants()
        {
            // Derived from kinematics: h = 0.5 * g * t^2 -> g = 2h / t^2, v0 = g * t
            _gravityNormal = (2f * jumpHeight) / (timeToApex * timeToApex);
            _initialJumpVelocity = _gravityNormal * timeToApex;
            if (_rb != null)
            {
                _rb.gravityScale = _gravityNormal / 9.81f;
            }
        }

        private void Update()
        {
            // Input read
            _moveInput = Input.GetAxisRaw("Horizontal");

            // Ground detection
            bool wasGrounded = _isGrounded;
            if (groundCheck != null)
            {
                _isGrounded = Physics2D.OverlapCircle(groundCheck.position, groundCheckRadius, groundLayer);
            }
            else
            {
                _isGrounded = Mathf.Abs(GetVelocity().y) < 0.05f;
            }

            // Landing squash
            if (!wasGrounded && _isGrounded)
            {
                if (characterRig != null) characterRig.TriggerSquash(0.75f, 1.25f);
                Ref2GameJuice.Shake(0.08f);
            }

            // Coyote Counter
            if (_isGrounded) _coyoteCounter = coyoteTime;
            else _coyoteCounter -= Time.deltaTime;

            // Jump Buffer Counter
            if (Input.GetButtonDown("Jump")) _bufferCounter = jumpBufferTime;
            else _bufferCounter -= Time.deltaTime;

            // Execute buffered jump
            if (_bufferCounter > 0f && _coyoteCounter > 0f)
            {
                ExecuteJump();
            }

            // Notify rig of motion
            if (characterRig != null)
            {
                characterRig.SetMoveInput(_moveInput, _isGrounded, GetVelocity());
            }
        }

        private void FixedUpdate()
        {
            Vector2 vel = GetVelocity();

            // Horizontal acceleration & friction
            float targetSpeed = _moveInput * moveSpeed;
            float accelRate = (Mathf.Abs(targetSpeed) > 0.01f) ? acceleration : deceleration;
            vel.x = Mathf.MoveTowards(vel.x, targetSpeed, accelRate * Time.fixedDeltaTime);

            // Gravity modifiers (apex hang & snappy fall)
            float gravityScale = _gravityNormal / 9.81f;

            if (Mathf.Abs(vel.y) < apexHangThreshold)
            {
                gravityScale *= apexHangGravityMult; // Floaty apex hang
            }
            else if (vel.y < 0f)
            {
                gravityScale *= fallMultiplier; // Fast snappy fall
            }
            else if (vel.y > 0f && !Input.GetButton("Jump"))
            {
                gravityScale *= lowJumpMultiplier; // Cut short hop
            }

            _rb.gravityScale = gravityScale;
            SetVelocity(vel);
        }

        private void ExecuteJump()
        {
            Vector2 vel = GetVelocity();
            vel.y = _initialJumpVelocity;
            SetVelocity(vel);

            _bufferCounter = 0f;
            _coyoteCounter = 0f;

            if (characterRig != null) characterRig.TriggerSquash(1.3f, 0.7f); // Stretch on launch
        }

        private Vector2 GetVelocity()
        {
#if UNITY_6000_0_OR_NEWER
            return _rb.linearVelocity;
#else
            return _rb.velocity;
#endif
        }

        private void SetVelocity(Vector2 v)
        {
#if UNITY_6000_0_OR_NEWER
            _rb.linearVelocity = v;
#else
            _rb.velocity = v;
#endif
        }

        private void OnDrawGizmosSelected()
        {
            if (groundCheck != null)
            {
                Gizmos.color = Color.green;
                Gizmos.DrawWireSphere(groundCheck.position, groundCheckRadius);
            }
        }
    }
}
