plugins { id("com.android.application") }
android {
    namespace = "com.dialed.probe"
    compileSdk = 36
    defaultConfig { applicationId = "com.dialed.probe"; minSdk = 33; targetSdk = 35; versionCode = 1; versionName = "1" }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
}
dependencies { implementation("androidx.wear.watchface:watchface-complications-data-source:1.2.1") }
