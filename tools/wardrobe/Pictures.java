import java.nio.file.*;
import javax.imageio.ImageIO;

/**
 * Names the pictures that Google's push validator cannot read. It says only "Memory footprint ... Coordinate out of bounds!",
 * never which picture. Run with the validator in the class path (its picture reader is in there). args: folders of faces.
 */
class Pictures {
    public static void main(String[] a) throws Exception {
        ImageIO.scanForPlugins();
        for (String folder : a)
            try (var all = Files.walk(Path.of(folder))) {
                for (Path p : (Iterable<Path>) all.filter(f -> f.toString().matches(".*\\.(webp|png)")).sorted()::iterator)
                    try {
                        if (ImageIO.read(p.toFile()) == null) System.out.println("::error::no reader for " + p);
                    } catch (Throwable t) {
                        StackTraceElement[] s = t.getStackTrace();
                        String at = "";
                        for (int i = 0; i < Math.min(5, s.length); i++) at += " < " + s[i].getClassName().replaceAll(".*\\.", "") + "." + s[i].getMethodName() + ":" + s[i].getLineNumber();
                        System.out.println("::error::cannot read " + p + ": " + t.getMessage() + at);
                    }
            }
    }
}
