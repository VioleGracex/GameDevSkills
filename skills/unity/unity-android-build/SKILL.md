---
name: unity-android-build
description: "Build and test Unity for Android."
---

# Unity Android Build & Automation Runbook

This skill provides step-by-step guidance and best practices for building, signing, and optimizing Unity projects for Android.

---

## 1. Custom Gradle Templates

Unity generates Gradle build scripts by default, but production projects should customize them via **Project Settings > Player > Android > Publishing Settings**:
- **Custom Main Gradle Template** (`mainTemplate.gradle`)
- **Custom Launcher Gradle Template** (`launcherTemplate.gradle`)
- **Custom Base Gradle Template** (`baseProjectTemplate.gradle`)
- **Custom Gradle Properties Template** (`gradleTemplate.properties`)

### Recommended `gradleTemplate.properties` Optimizations:
```properties
org.gradle.jvmargs=-Xmx4096M -XX:+UseG1GC
org.gradle.parallel=true
org.gradle.caching=true
android.useAndroidX=true
android.enableJetifier=true
```

---

## 2. Automated Command-Line Build Script (C#)

Add an Editor script in `Assets/Editor/AndroidBuildPipeline.cs`:

```csharp
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEngine;

public static class AndroidBuildPipeline
{
    public static void BuildAppBundle()
    {
        string[] scenes = { "Assets/Scenes/MainScene.unity" };
        string outputPath = "Builds/Android/game.aab";

        EditorUserBuildSettings.buildAppBundle = true;
        EditorUserBuildSettings.androidBuildSubtarget = MobileTextureSubtarget.Generic;

        // Keystore configuration from Environment variables
        PlayerSettings.Android.useCustomKeystore = true;
        PlayerSettings.Android.keystoreName = System.Environment.GetEnvironmentVariable("ANDROID_KEYSTORE_PATH");
        PlayerSettings.Android.keystorePass = System.Environment.GetEnvironmentVariable("ANDROID_KEYSTORE_PASS");
        PlayerSettings.Android.keyaliasName = System.Environment.GetEnvironmentVariable("ANDROID_KEYALIAS_NAME");
        PlayerSettings.Android.keyaliasPass = System.Environment.GetEnvironmentVariable("ANDROID_KEYALIAS_PASS");

        BuildPlayerOptions buildOptions = new BuildPlayerOptions
        {
            scenes = scenes,
            locationPathName = outputPath,
            target = BuildTarget.Android,
            options = BuildOptions.None
        };

        BuildReport report = BuildPipeline.BuildPlayer(buildOptions);
        if (report.summary.result == BuildResult.Succeeded)
        {
            Debug.Log($"Android Build Succeeded: {report.summary.totalSize} bytes");
        }
        else
        {
            Debug.LogError($"Android Build Failed: {report.summary.totalErrors} errors");
            EditorApplication.Exit(1);
        }
    }
}
```

---

## 3. ProGuard / R8 Obfuscation & Shrinking

When enabling Minification for Release builds (**Project Settings > Player > Android > Minify > Release**), supply custom ProGuard rules in `Assets/Plugins/Android/proguard-user.txt`:

```proguard
# Preserve Unity Engine native calls & JNI bridges
-keep class com.unity3d.player.** { *; }
-keep interface com.unity3d.player.** { *; }

# Preserve custom C# <-> Android Java plugins
-keep class com.yourcompany.plugins.** { *; }

# Ignore common harmless reflection warnings
-dontwarn com.google.android.gms.**
```

---

## 4. NDK Stack Trace Symbolication

For IL2CPP builds, ensure debug symbols are retained for Google Play crash reporting:
- Set **Player Settings > Android > Configuration > Create symbols.zip** to `Debugging` or `Public`.
- Google Play Console / Firebase Crashlytics accepts these `symbols.zip` files to symbolicate native C++ crashes.

## Full description (for search)
Runbooks and best practices for Unity Android automated build pipelines (Gradle export, custom templates, Proguard/R8 rules, Keystore signing, NDK symbols, debugging).
