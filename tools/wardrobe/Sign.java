import com.android.apksig.ApkSigner;
import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.security.cert.X509Certificate;
import java.util.*;

/** Signs many APKs in one JVM. args: keystore, then a file with "in TAB out" lines. */
class Sign {
    public static void main(String[] a) throws Exception {
        char[] pass = "android".toCharArray();
        KeyStore ks = KeyStore.getInstance(new File(a[0]), pass);
        String alias = ks.aliases().nextElement();
        PrivateKey key = (PrivateKey) ks.getKey(alias, pass);
        List<X509Certificate> certs = List.of((X509Certificate) ks.getCertificate(alias));
        Files.readAllLines(Path.of(a[1])).parallelStream().forEach(line -> {
            String[] p = line.split("\t");
            try {
                var signer = new ApkSigner.SignerConfig.Builder("faces", key, certs).build();
                new ApkSigner.Builder(List.of(signer))
                        .setInputApk(new File(p[0])).setOutputApk(new File(p[1]))
                        .setMinSdkVersion(36).setV1SigningEnabled(false)
                        .setV2SigningEnabled(true).setV3SigningEnabled(true).setV4SigningEnabled(false)
                        .setAlignmentPreserved(true).build().sign();
            } catch (Exception e) {
                throw new RuntimeException(p[0], e);
            }
        });
    }
}
