import android.content.Context;
import android.hardware.*;
import android.os.*;

/** Keeps the hand sensor of the test watch awake, as on a real watch, and says how many readings come each second. Keep <microseconds> */
public class Keep implements SensorEventListener {
    static int n; static float last; static int fresh;
    public void onSensorChanged(SensorEvent e) { n++; if (e.values[0] != last) fresh++; last = e.values[0]; }
    public void onAccuracyChanged(Sensor s, int a) { }
    public static void main(String[] a) throws Exception {
        Looper.prepareMainLooper();
        Object t = Class.forName("android.app.ActivityThread").getMethod("systemMain").invoke(null);
        Context c = (Context) t.getClass().getMethod("getSystemContext").invoke(t);
        try { c = c.createPackageContext("com.android.shell", 0); } catch (Exception e) { System.out.println("no shell context " + e); }
        SensorManager m = (SensorManager) c.getSystemService("sensor");
        Sensor s = m.getDefaultSensor(Sensor.TYPE_ACCELEROMETER);
        System.out.println("KEEP " + m.registerListener(new Keep(), s, Integer.parseInt(a[0])) + " " + s);
        final Handler h = new Handler();
        h.postDelayed(new Runnable() { public void run() { System.out.println("KEEP " + n + " " + fresh); n = fresh = 0; h.postDelayed(this, 1000); } }, 1000);
        Looper.loop();
    }
}
