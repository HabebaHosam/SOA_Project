package com.medibook.config;

import java.io.IOException;
import java.io.InputStream;
import java.time.Duration;
import java.util.Properties;

/**
 * Loads microservice base URLs and team settings from config.properties.
 */
public final class ServiceConfig {

    private static final Properties PROPS = loadProperties();

    public static final int TEAM_NUMBER = Integer.parseInt(require("team.number"));
    public static final String CLINIC_NAME = require("clinic.name");

    public static final String APPOINTMENT_BASE_URL = stripTrailingSlash(require("appointment.service.url"));
    public static final String DOCTOR_BASE_URL = stripTrailingSlash(require("doctor.service.url"));
    public static final String BILLING_BASE_URL = stripTrailingSlash(require("billing.service.url"));
    public static final String PATIENT_BASE_URL = stripTrailingSlash(require("patient.service.url"));
    public static final String NOTIFICATION_BASE_URL = stripTrailingSlash(require("notification.service.url"));

    public static final Duration REQUEST_TIMEOUT = Duration.ofSeconds(
            Long.parseLong(require("request.timeout.seconds")));
    public static final Duration APPOINTMENT_REQUEST_TIMEOUT = Duration.ofSeconds(
            Long.parseLong(require("appointment.timeout.seconds")));

    public static final String PATIENT_ID_ATTRIBUTE = "patient_id";
    public static final String PATIENT_ATTRIBUTE = "loggedInPatient";

    private ServiceConfig() {
    }

    private static Properties loadProperties() {
        Properties props = new Properties();
        try (InputStream in = ServiceConfig.class.getClassLoader().getResourceAsStream("config.properties")) {
            if (in == null) {
                throw new IllegalStateException("Missing config.properties on classpath");
            }
            props.load(in);
            return props;
        } catch (IOException ex) {
            throw new IllegalStateException("Failed to load config.properties", ex);
        }
    }

    private static String require(String key) {
        String value = PROPS.getProperty(key);
        if (value == null || value.isBlank()) {
            throw new IllegalStateException("Missing property in config.properties: " + key);
        }
        return value.trim();
    }

    private static String stripTrailingSlash(String url) {
        return url.endsWith("/") ? url.substring(0, url.length() - 1) : url;
    }
}
