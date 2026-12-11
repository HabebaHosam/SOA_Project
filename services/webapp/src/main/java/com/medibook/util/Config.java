package com.medibook.util;

import java.io.InputStream;
import java.util.Properties;

/** Reads config.properties once. All URLs and the team number T live there. */
public final class Config {
    private static final Properties PROPS = new Properties();

    static {
        try (InputStream in = Config.class.getClassLoader().getResourceAsStream("config.properties")) {
            PROPS.load(in);
        } catch (Exception e) {
            throw new ExceptionInInitializerError(e);
        }
    }

    public static final int T = Integer.parseInt(PROPS.getProperty("team.number"));
    public static final String CLINIC_NAME = "MediBook-" + T;

    private Config() {}

    public static String get(String key) {
        return PROPS.getProperty(key);
    }

    public static int timeoutSeconds() {
        return Integer.parseInt(PROPS.getProperty("request.timeout.seconds", "3"));
    }
}
