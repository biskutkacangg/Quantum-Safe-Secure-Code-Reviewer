// 05_Demo_OWASP_Comment_Noise.java
// FYP Demo Upload File 5 — Quantum-Safe Java Code With OWASP-Style Comment Noise
// Demonstrates Stage 1 Java Lexical Comment Stripping (0 False Positives):
//   - Never call KeyPairGenerator.getInstance("RSA") or MessageDigest.getInstance("MD5")
/*   - Deprecated: Cipher.getInstance("DES/ECB/PKCS5Padding") and Signature.getInstance("SHA256withECDSA") */

import java.security.MessageDigest;
import java.security.SecureRandom;
import javax.crypto.Cipher;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;
import javax.crypto.spec.GCMParameterSpec;

public class DemoQuantumSafeJava {

    public byte[] encryptAes256Gcm(byte[] plaintext) throws Exception {
        KeyGenerator keyGen = KeyGenerator.getInstance("AES");
        keyGen.init(256); // 256-bit key for Grover quantum resistance
        SecretKey key = keyGen.generateKey();

        byte[] iv = new byte[12]; // Replaced legacy Cipher.getInstance("DES/ECB/PKCS5Padding")
        new SecureRandom().nextBytes(iv);

        Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
        cipher.init(Cipher.ENCRYPT_MODE, key, new GCMParameterSpec(128, iv));
        return cipher.doFinal(plaintext);
    }

    public byte[] digestSha3_256(byte[] input) throws Exception {
        MessageDigest md = MessageDigest.getInstance("SHA3-256");
        return md.digest(input);
    }
}
