package com.medibook.util;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonParseException;
import com.google.gson.ToNumberPolicy;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.List;
import java.util.Map;

/** Calls the Flask services over REST/JSON with java.net.http.HttpClient. */
public final class ApiClient {

    private static final HttpClient CLIENT = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(Config.timeoutSeconds()))
            .build();

    // LONG_OR_DOUBLE: 1 stays 1 (not 1.0), 600.00 stays a decimal
    private static final Gson GSON = new GsonBuilder()
            .setObjectToNumberStrategy(ToNumberPolicy.LONG_OR_DOUBLE)
            .create();

    private ApiClient() {
    }

    /** Thrown when a service is down (connection refused / timeout). */
    public static class ServiceUnavailableException extends RuntimeException {
        public ServiceUnavailableException(Throwable cause) {
            super("This service is temporarily unavailable, please try again", cause);
        }
    }

    public static final class ApiResponse {
        public final int status;
        public final Object json;

        ApiResponse(int status, Object json) {
            this.status = status;
            this.json = json;
        }

        public boolean isOk() {
            return status >= 200 && status < 300;
        }

        @SuppressWarnings("unchecked")
        public Map<String, Object> asMap() {
            return json instanceof Map ? (Map<String, Object>) json : Map.of();
        }

        // @SuppressWarnings("unchecked")
        // public List<Map<String, Object>> asList() {
        // return json instanceof List ? (List<Map<String, Object>>) json : List.of();
        // }

        @SuppressWarnings("unchecked")
        public List<Map<String, Object>> asList() {
            if (json instanceof List) {
                return (List<Map<String, Object>>) json;
            }
            if (json instanceof Map) {
                for (Object v : ((Map<?, ?>) json).values()) {
                    if (v instanceof List)
                        return (List<Map<String, Object>>) v;
                }
            }
            return List.of();
        }

        /** The service's own error.message, or a generic text. */
        public String errorMessage() {
            Object err = asMap().get("error");
            if (err instanceof Map) {
                Object msg = ((Map<?, ?>) err).get("message");
                if (msg != null)
                    return msg.toString();
            }
            return "The service returned an unexpected response (HTTP " + status + ").";
        }
    }

    public static ApiResponse get(String url) {
        return send(HttpRequest.newBuilder(URI.create(url)).GET());
    }

    /** The JSON body is built with Gson, never with String.format. */
    public static ApiResponse post(String url, Map<String, Object> body) {
        return send(HttpRequest.newBuilder(URI.create(url))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(GSON.toJson(body), StandardCharsets.UTF_8)));
    }

    private static ApiResponse send(HttpRequest.Builder builder) {
        try {
            HttpRequest request = builder
                    .timeout(Duration.ofSeconds(Config.timeoutSeconds()))
                    .header("Accept", "application/json")
                    .build();
            HttpResponse<String> response = CLIENT.send(request,
                    HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
            Object json = null;
            try {
                json = GSON.fromJson(response.body(), Object.class);
            } catch (JsonParseException ignored) {
                // body was not JSON; json stays null
            }
            return new ApiResponse(response.statusCode(), json);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new ServiceUnavailableException(e);
        } catch (IOException e) {
            throw new ServiceUnavailableException(e);
        }
    }
}
