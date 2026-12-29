---
name: unity-patterns
description: "Unity patterns: pooling, UniTask, ScriptableObjects."
---

# Unity Patterns & Best Practices Guide

This skill provides architectural guidance, design patterns, and performance optimizations for Unity projects.

---

## 1. Memory Management & Object Pooling

- **Avoid frequent `Instantiate()` and `Destroy()`** during runtime to minimize Garbage Collection (GC) pauses.
- **`UnityEngine.Pool` Pattern (Unity 2021+)**:
  ```csharp
  using UnityEngine;
  using UnityEngine.Pool;

  public class ProjectilePool : MonoBehaviour
  {
      [SerializeField] private Projectile prefab;
      private IObjectPool<Projectile> pool;

      private void Awake()
      {
          pool = new ObjectPool<Projectile>(
              createFunc: () => Instantiate(prefab),
              actionOnGet: projectile => projectile.gameObject.SetActive(true),
              actionOnRelease: projectile => projectile.gameObject.SetActive(false),
              actionOnDestroy: projectile => Destroy(projectile.gameObject),
              collectionCheck: true,
              defaultCapacity: 20,
              maxSize: 100
          );
      }

      public Projectile Spawn(Vector3 position, Quaternion rotation)
      {
          var projectile = pool.Get();
          projectile.transform.SetPositionAndRotation(position, rotation);
          projectile.Init(pool);
          return projectile;
      }
  }
  ```

---

## 2. Asynchronous Programming: UniTask vs. Coroutines

- **Prefer UniTask** (or C# `Task` with proper cancellation tokens) over Unity Coroutines for zero-allocation async flows, return values, and structured error handling.
- **UniTask Best Practices**:
  ```csharp
  using System.Threading;
  using Cysharp.Threading.Tasks;
  using UnityEngine;

  public class EnemySpawner : MonoBehaviour
  {
      public async UniTask SpawnWaveAsync(int count, CancellationToken ct)
      {
          for (int i = 0; i < count; i++)
          {
              ct.ThrowIfCancellationRequested();
              SpawnEnemy();
              await UniTask.Delay(1000, cancellationToken: ct);
          }
      }
  }
  ```
- Always pass `this.GetCancellationTokenOnDestroy()` to avoid memory leaks when GameObjects are destroyed during execution.

---

## 3. ScriptableObject-Driven Architectures (SO Architecture)

- Decouple systems using ScriptableObject Game Events and Shared Variables.
- **Event Architecture**:
  - `GameEventSO`: Contains `List<GameEventListener>` and `Raise()` method.
  - `GameEventListener`: Registers on `OnEnable()` and unregisters on `OnDisable()`.
- **Runtime Sets**: Use ScriptableObjects holding runtime collections (e.g., active enemies, active player units) to eliminate singleton finders like `FindObjectsOfType`.

---

## 4. Unity DOTS / ECS (Data-Oriented Technology Stack)

- Use **Entities**, **Components (IComponentData)**, and **ISystem / SystemBase** for high-volume, performance-critical gameplay elements.
- Always use `BurstCompile` on jobs and ISystems.
- Keep components unmanaged and blittable (value types only).

---

## 5. Universal Render Pipeline (URP) & ShaderLab

- Structure custom URP shaders using HLSL subprograms within `HLSLPROGRAM ... ENDHLSL`.
- Include standard URP headers:
  ```hlsl
  #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
  #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
  ```
- Use `CBUFFER_START(UnityPerMaterial)` to support the **SRP Batcher** for maximum draw-call efficiency.

## Full description (for search)
Guidelines, architectures, and performance best practices for Unity game development (Object Pooling, UniTask vs Coroutines, ScriptableObject architectures, DOTS/ECS, clean ShaderLab/URP shaders).
