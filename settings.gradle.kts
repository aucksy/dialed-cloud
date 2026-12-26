pluginManagement {
    repositories {
        google {
            content {
                includeGroupByRegex("com\\.android.*")
                includeGroupByRegex("com\\.google.*")
                includeGroupByRegex("androidx.*")
            }
        }
        maven("https://maven-central.storage-download.googleapis.com/maven2/") // a mirror: Central itself sometimes answers 429
        mavenCentral()
        gradlePluginPortal()
    }
}

plugins {
    id("org.gradle.toolchains.foojay-resolver-convention") version "1.0.0"
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        maven("https://maven-central.storage-download.googleapis.com/maven2/") // a mirror: Central itself sometimes answers 429
        mavenCentral()
        // Transitive dep of the runtime WFP validator (debug sideload, Phase 4A).
        maven {
            url = uri("https://jitpack.io")
            content { includeGroup("com.github.xgouchet") }
        }
    }
}

rootProject.name = "Dialed"

// :wear-common = what the phone and the watch say to each other. :wear = the watch app.
include(":app", ":wear-common", ":wear")

// Draws a face live, on the phone and on the watch, straight from the face APK (faces/player/README.md).
include(":player")
project(":player").projectDir = file("faces/player/lib")
