// 03_Demo_Java_CryptoAPI_Service.java
// FYP Demo Upload File 3 — Java JCA Legacy Cryptography Service
// Demonstrates Java JCA detection + real JDK javac PQC patch compilation.

import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.MessageDigest;
import java.security.Signature;
import java.security.spec.ECGenParameterSpec;
import javax.crypto.Cipher;
import javax.crypto.KeyAgreement;
import javax.crypto.KeyGenerator;
import javax.crypto.SecretKey;

public class DemoJavaCryptoService {

    public KeyPair generateLegacyRsaKey() throws Exception {
        KeyPairGenerator kpg = KeyPairGenerator.getInstance("RSA");
        kpg.initialize(2048);
        return kpg.generateKeyPair();
    }

    public byte[] signWithEcdsa(byte[] payload) throws Exception {
        KeyPairGenerator kpg = KeyPairGenerator.getInstance("EC");
        kpg.initialize(new ECGenParameterSpec("secp256r1"));
        KeyPair kp = kpg.generateKeyPair();

        Signature sig = Signature.getInstance("SHA256withECDSA");
        sig.initSign(kp.getPrivate());
        sig.update(payload);
        return sig.sign();
    }

    public KeyAgreement initEcdhAgreement() throws Exception {
        return KeyAgreement.getInstance("ECDH");
    }

    public byte[] encryptWithDes(byte[] plaintext) throws Exception {
        KeyGenerator kgen = KeyGenerator.getInstance("DES");
        SecretKey key = kgen.generateKey();
        Cipher cipher = Cipher.getInstance("DES/ECB/PKCS5Padding");
        cipher.init(Cipher.ENCRYPT_MODE, key);
        return cipher.doFinal(plaintext);
    }

    public byte[] digestWithMd5(byte[] data) throws Exception {
        MessageDigest md = MessageDigest.getInstance("MD5");
        return md.digest(data);
    }
}
