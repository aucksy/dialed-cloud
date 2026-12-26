# R8 takes out what is not used. It does not rename, so that a crash report can be read.
-dontobfuscate

# Part of the system on a watch, not of this app.
-dontwarn com.google.wear.**
