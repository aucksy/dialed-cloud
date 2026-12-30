plugins {
    // AGP 9 has built-in Kotlin — applying org.jetbrains.kotlin.android is fatal
    // (https://kotl.in/gradle/agp-built-in-kotlin). Only AGP + the Compose compiler.
    alias(libs.plugins.android.application)
    alias(libs.plugins.compose.compiler)
}

android {
    // Distinct namespace (R/BuildConfig package) from :app, but the SAME applicationId —
    // the Wear companion ships under the same name so Play pairs the two APKs, the Data
    // Layer connects them, and (critically) the WFP validation tokens minted in CI with
    // --package_name=com.dialedfaces.app match this app as the "marketplace" caller.
    namespace = "com.dialed.app.wear"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.dialedfaces.app"
        minSdk = 33          // WFP itself needs API 36; gated at runtime via isSupported().
        targetSdk = 36
        versionCode = 2015 // the phone app has 2014
        versionName = "1.11.1"
        vectorDrawables { useSupportLibrary = true }
        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    // Same stable committed key as :app (see :app build.gradle.kts) — pins the signature across
    // builds so upgrades install in place, and keeps phone+wear on one cert so they pair.
    signingConfigs {
        getByName("debug") {
            storeFile = file("$rootDir/dialed-app-debug.keystore")
            storePassword = "android"
            keyAlias = "androiddebugkey"
            keyPassword = "android"
        }
    }

    buildTypes {
        release {
            // The one people get: small, and not "debuggable" (Android runs a debuggable Compose app much slower).
            isMinifyEnabled = true
            isShrinkResources = true
            signingConfig = signingConfigs.getByName("debug") // the one stable key, see above
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro",
            )
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    buildFeatures {
        compose = true
        buildConfig = true
    }
    testOptions {
        unitTests.isIncludeAndroidResources = true
        unitTests.all {
            // WatchScreensTest draws every state of the app and keeps the pictures.
            it.maxHeapSize = "2g"
            it.systemProperty("robolectric.graphicsMode", "NATIVE")
            // Google's copy of Maven Central: the original sometimes says no to GitHub.
            it.systemProperty("robolectric.dependency.repo.url", "https://maven-central.storage-download.googleapis.com/maven2")
            it.systemProperty("robolectric.dependency.repo.id", "google-mirror")
            it.systemProperty("robolectric.pixelCopyRenderMode", "hardware")
            it.systemProperty("faces.root", "$rootDir/faces")
            it.systemProperty("screens.out", layout.buildDirectory.dir("screens").get().asFile.absolutePath)
            it.outputs.dir(layout.buildDirectory.dir("screens")).withPropertyName("screens")
        }
    }
}

kotlin {
    jvmToolchain(17)
}

dependencies {
    implementation(project(":wear-common"))
    implementation(project(":player")) // draws the face live

    // Compose core (layout/Canvas/graphics) via the shared BOM; Wear Compose M3 is versioned
    // independently and pulls its own compatible compose-ui/foundation.
    implementation(platform(libs.compose.bom))
    implementation(libs.compose.ui)
    implementation(libs.compose.ui.graphics)
    implementation(libs.compose.foundation)
    implementation(libs.compose.ui.tooling.preview)

    implementation(libs.wear.compose.material3)
    implementation(libs.wear.compose.foundation)

    implementation(libs.core.ktx)
    implementation(libs.activity.compose)
    implementation(libs.lifecycle.viewmodel.compose)
    implementation(libs.lifecycle.runtime.compose)
    implementation(libs.datastore.preferences)

    // Watch Face Push + the phone<->watch Data Layer transport.
    implementation(libs.watchface.push)
    implementation(libs.play.services.wearable)
    implementation(libs.coroutines.play.services)
    implementation(libs.wear.remote.interactions) // RemoteActivityHelper: actually open the phone app
    // Play services bring a Fragment library of 2018, which breaks the answer to a permission question.
    constraints { implementation("androidx.fragment:fragment:1.8.9") }

    debugImplementation(libs.compose.ui.tooling)
    debugImplementation(libs.wear.compose.ui.tooling)

    debugImplementation(libs.compose.ui.test.manifest)
    testImplementation(libs.junit)
    testImplementation(libs.robolectric)
    testImplementation(platform(libs.compose.bom))
    testImplementation(libs.compose.ui.test.junit4)
    androidTestImplementation(libs.junit)
    androidTestImplementation(libs.androidx.test.runner)
    androidTestImplementation(libs.androidx.test.junit)
}
