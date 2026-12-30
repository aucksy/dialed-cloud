plugins {
    // AGP 9 has built-in Kotlin support — applying org.jetbrains.kotlin.android is now
    // fatal (https://kotl.in/gradle/agp-built-in-kotlin). Only AGP + the Compose compiler.
    alias(libs.plugins.android.application)
    alias(libs.plugins.compose.compiler)
}

android {
    namespace = "com.dialed.app"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.dialedfaces.app"
        minSdk = 26 // Android 8: some testers have such phones. (A watch with Wear OS 6 wants a phone with Android 11 or newer.)
        targetSdk = 36
        versionCode = 2014 // the watch app has 2015: in the Play Store each file needs its own number
        versionName = "1.11.1"
        vectorDrawables { useSupportLibrary = true }
    }

    // STABLE signing key (committed, throwaway) — NOT the ephemeral per-CI-run debug keystore.
    // A regenerated debug key each build gave every release a different signature, so an
    // in-place upgrade was rejected ("app not compatible / can't install"). This pins one key so
    // upgrades install over each other forever. Distinct from dialed-faces.keystore (WFP rule:
    // face APKs must be signed with a different key than the marketplace app). :app and :wear
    // share this key so the Data Layer still pairs the two APKs.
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
                "proguard-rules.pro"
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
    packaging {
        resources { excludes += "/META-INF/{AL2.0,LGPL2.1}" }
    }
    // Nothing newer than the oldest phone, unless the code asks first.
    lint {
        checkOnly += "NewApi"
        checkDependencies = true
        abortOnError = true
    }
    testOptions {
        unitTests.isIncludeAndroidResources = true
        unitTests.all {
            // ScreensTest draws every screen with the real faces and keeps the pictures.
            it.maxHeapSize = "3g"
            it.systemProperty("robolectric.graphicsMode", "NATIVE")
            // Google's copy of Maven Central: the original sometimes says no to GitHub.
            it.systemProperty("robolectric.dependency.repo.url", "https://maven-central.storage-download.googleapis.com/maven2")
            it.systemProperty("robolectric.dependency.repo.id", "google-mirror")
            it.systemProperty("robolectric.pixelCopyRenderMode", "hardware")
            it.systemProperty("faces.root", "$rootDir/faces")
            it.systemProperty("line.json", "$rootDir/tools/line.json")
            it.systemProperty("screens.out", layout.buildDirectory.dir("screens").get().asFile.absolutePath)
            it.outputs.dir(layout.buildDirectory.dir("screens")).withPropertyName("screens")
            // LineTest reads the real packs and writes the looks for the watch test.
            it.inputs.files(fileTree("src/main/assets/faces"), "$rootDir/tools/line.json").withPropertyName("packs")
            it.outputs.dir(layout.buildDirectory.dir("proof")).withPropertyName("proof")
        }
    }
}

kotlin {
    jvmToolchain(17)
}

dependencies {
    implementation(project(":wear-common"))
    implementation(project(":player")) // draws the faces live

    implementation(platform(libs.compose.bom))
    implementation(libs.compose.ui)
    implementation(libs.compose.ui.graphics)
    implementation(libs.compose.ui.tooling.preview)
    implementation(libs.compose.material3)

    implementation(libs.core.ktx)
    implementation(libs.activity.compose)
    implementation(libs.lifecycle.viewmodel.compose)
    implementation(libs.lifecycle.runtime.compose)
    implementation(libs.core.splashscreen)
    implementation(libs.datastore.preferences)

    implementation(libs.billing) // Google Play takes the payment
    implementation(libs.age.signals) // the age group, only where a law asks for it (AgeCheck)

    // phone -> watch, over the Data Layer
    implementation(libs.play.services.wearable)
    implementation(libs.coroutines.play.services)

    // Opens the Play listing ON THE WATCH from onboarding screen 3 (same artifact the wear module
    // already uses to open the phone app). Dormant until Dialed is actually published — see
    // WatchAppInstaller.PLAY_LISTING_LIVE.
    implementation(libs.wear.remote.interactions)
    // A Google library brings a Fragment library of 2019 (1.1.0). Google Play calls it outdated (28 Dec 2026). The watch app has the same line.
    constraints { implementation("androidx.fragment:fragment:1.8.9") }

    debugImplementation(libs.compose.ui.tooling)
    debugImplementation(libs.compose.ui.test.manifest)

    testImplementation(libs.junit)
    testImplementation(libs.robolectric)
    testImplementation(platform(libs.compose.bom))
    testImplementation(libs.compose.ui.test.junit4)
}
