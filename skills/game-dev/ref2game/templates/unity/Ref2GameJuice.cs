using System.Collections;
using UnityEngine;

namespace Ref2Game
{
    /// <summary>
    /// Global Game Feel & Juice Event Bus: Hit-Stop, Screen Shake, and Impact Effects.
    /// </summary>
    public class Ref2GameJuice : MonoBehaviour
    {
        public static Ref2GameJuice Instance { get; private set; }

        private Coroutine _hitStopCoroutine;

        private void Awake()
        {
            if (Instance != null && Instance != this)
            {
                Destroy(gameObject);
                return;
            }
            Instance = this;
        }

        /// <summary>
        /// Triggers camera trauma shake (0.0 to 1.0).
        /// </summary>
        public static void Shake(float trauma)
        {
            if (Ref2GameCameraFollow.Instance != null)
            {
                Ref2GameCameraFollow.Instance.AddTrauma(trauma);
            }
        }

        /// <summary>
        /// Freezes game time briefly for impactful hits (hit-stop).
        /// </summary>
        public static void HitStop(float durationSeconds, float slowScale = 0.02f)
        {
            if (Instance != null)
            {
                if (Instance._hitStopCoroutine != null)
                {
                    Instance.StopCoroutine(Instance._hitStopCoroutine);
                }
                Instance._hitStopCoroutine = Instance.StartCoroutine(Instance.HitStopRoutine(durationSeconds, slowScale));
            }
        }

        private IEnumerator HitStopRoutine(float duration, float scale)
        {
            Time.timeScale = scale;
            yield return new WaitForSecondsRealtime(duration);
            Time.timeScale = 1.0f;
            _hitStopCoroutine = null;
        }
    }
}
