package com.medibook.http;

import com.google.gson.Gson;
import com.google.gson.JsonSyntaxException;
import com.medibook.config.ServiceConfig;

import java.io.IOException;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.net.http.HttpTimeoutException;
import java.nio.charset.StandardCharsets;
import java.util.logging.Level;
import java.util.logging.Logger;

/**
 * Shared Java HttpClient for the Patient and Doctor &amp; Schedule services.
 * The client is thread-safe and applies the project-wide 3 second timeout.
 */
public final class ApiClient {

    private static final Logger LOG = Logger.getLogger(ApiClient.class.getName());
    private static final ApiClient INSTANCE = new ApiClient();

    private final HttpClient httpClient;
    private final Gson gson;

    private ApiClient() {
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(ServiceConfig.REQUEST_TIMEOUT)
                .followRedirects(HttpClient.Redirect.NEVER)
                .build();
        this.gson = new Gson();
    }

    public static ApiClient getInstance() {
        return INSTANCE;
    }

    public Gson gson() {
        return gson;
    }

    public ServiceResponse get(String serviceName, String url) {
        HttpRequest request = HttpRequest.newBuilder(java.net.URI.create(url))
                .timeout(ServiceConfig.REQUEST_TIMEOUT)
                .header("Accept", "application/json")
                .GET()
                .build();
        return send(serviceName, request);
    }

    public ServiceResponse postJson(String serviceName, String url, Object body) {
        return sendJson(serviceName, "POST", url, body);
    }

    public ServiceResponse putJson(String serviceName, String url, Object body) {
        return sendJson(serviceName, "PUT", url, body);
    }

    public ServiceResponse put(String serviceName, String url) {
        HttpRequest request = HttpRequest.newBuilder(java.net.URI.create(url))
                .timeout(ServiceConfig.REQUEST_TIMEOUT)
                .header("Accept", "application/json")
                .PUT(HttpRequest.BodyPublishers.noBody())
                .build();
        return send(serviceName, request);
    }

    private ServiceResponse sendJson(String serviceName, String method, String url, Object body) {
        String json = gson.toJson(body);
        HttpRequest request = HttpRequest.newBuilder(java.net.URI.create(url))
                .timeout(ServiceConfig.REQUEST_TIMEOUT)
                .header("Accept", "application/json")
                .header("Content-Type", "application/json; charset=UTF-8")
                .method(method, HttpRequest.BodyPublishers.ofString(json, StandardCharsets.UTF_8))
                .build();
        return send(serviceName, request);
    }

    public <T> T fromJson(String json, Class<T> type) {
        if (json == null || json.isBlank()) {
            return null;
        }
        try {
            return gson.fromJson(json, type);
        } catch (JsonSyntaxException ex) {
            LOG.log(Level.WARNING, "Could not parse JSON from a service response", ex);
            return null;
        }
    }

    private ServiceResponse send(String serviceName, HttpRequest request) {
        try {
            HttpResponse<String> response = httpClient.send(
                    request,
                    HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
            ServiceResponse result = ServiceResponse.http(response.statusCode(), response.body());
            if (!result.isSuccess()) {
                LOG.warning(() -> serviceName + " " + request.method() + " " + request.uri()
                        + " -> HTTP " + result.getStatusCode() + " " + result.getErrorCode());
            }
            return result;
        } catch (HttpTimeoutException ex) {
            LOG.log(Level.WARNING, serviceName + " timed out calling " + request.uri());
            return ServiceResponse.unreachable("This service is temporarily unavailable, please try again");
        } catch (IOException ex) {
            LOG.log(Level.WARNING, serviceName + " is unreachable at " + request.uri(), ex);
            return ServiceResponse.unreachable("This service is temporarily unavailable, please try again");
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            LOG.log(Level.WARNING, serviceName + " call interrupted", ex);
            return ServiceResponse.unreachable("This service is temporarily unavailable, please try again");
        }
    }
}
