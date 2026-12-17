package com.medibook.http;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.google.gson.JsonSyntaxException;

/**
 * Result of one call to a MediBook microservice.
 * Transport failures and JSON error bodies are both exposed as a message the page can show.
 */
public final class ServiceResponse {

    public static final String UNAVAILABLE_MESSAGE =
            "This service is temporarily unavailable, please try again";

    private final int statusCode;
    private final String body;
    private final String transportMessage;

    private ServiceResponse(int statusCode, String body, String transportMessage) {
        this.statusCode = statusCode;
        this.body = body == null ? "" : body;
        this.transportMessage = transportMessage;
    }

    public static ServiceResponse http(int statusCode, String body) {
        return new ServiceResponse(statusCode, body, null);
    }

    public static ServiceResponse unreachable(String message) {
        return new ServiceResponse(0, "", message);
    }

    public boolean isSuccess() {
        return transportMessage == null && statusCode >= 200 && statusCode < 300;
    }

    public int getStatusCode() {
        return statusCode;
    }

    public String getBody() {
        return body;
    }

    public String getErrorCode() {
        if (transportMessage != null) {
            return "SERVICE_UNAVAILABLE";
        }
        JsonObject error = errorObject();
        if (error != null && error.has("code") && error.get("code").isJsonPrimitive()) {
            return error.get("code").getAsString();
        }
        if (statusCode == 503) {
            return "SERVICE_UNAVAILABLE";
        }
        if (!isSuccess()) {
            return "HTTP_" + statusCode;
        }
        return null;
    }

    public String getErrorMessage() {
        if (transportMessage != null || statusCode == 503) {
            return UNAVAILABLE_MESSAGE;
        }
        JsonObject error = errorObject();
        if (error != null && error.has("message") && error.get("message").isJsonPrimitive()) {
            String message = error.get("message").getAsString();
            if (message != null && !message.isBlank()) {
                return message;
            }
        }
        if (!isSuccess()) {
            return "The service returned an unexpected error (HTTP " + statusCode + ").";
        }
        return null;
    }

    private JsonObject errorObject() {
        if (body.isBlank()) {
            return null;
        }
        try {
            JsonElement parsed = JsonParser.parseString(body);
            if (!parsed.isJsonObject()) {
                return null;
            }
            JsonObject root = parsed.getAsJsonObject();
            if (!root.has("error") || !root.get("error").isJsonObject()) {
                return null;
            }
            return root.getAsJsonObject("error");
        } catch (JsonSyntaxException ex) {
            return null;
        }
    }
}
