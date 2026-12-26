import com.google.android.wearable.watchface.validator.client.*;
import java.io.File;
import java.nio.file.*;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Google's push validator on many APKs in one JVM, the same call its command line makes.
 * args: calling app's package, then a file with one APK path a line. Writes <apk>.token.
 */
class Check {
    static final ThreadLocal<DwfValidator> VALIDATOR = ThreadLocal.withInitial(DwfValidatorFactory::create);

    public static void main(String[] a) throws Exception {
        AtomicInteger bad = new AtomicInteger();
        Files.readAllLines(Path.of(a[1])).parallelStream().forEach(apk -> {
            try {
                ValidationResult r = VALIDATOR.get().validate(new File(apk), a[0]);
                if (r.failures().isEmpty() && r.validationToken() != null && !r.validationToken().isBlank()) {
                    Files.writeString(Path.of(apk + ".token"), r.validationToken().trim());
                    return;
                }
                System.err.println("::error::" + apk + ": " + r.failures());
            } catch (Throwable t) {
                System.err.println("::error::" + apk + ": " + t);
            }
            bad.incrementAndGet();
        });
        System.exit(bad.get() == 0 ? 0 : 1);
    }
}
