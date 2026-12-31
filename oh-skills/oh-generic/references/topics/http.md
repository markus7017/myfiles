# HTTP Servlets, Manager Pages, HTTP Client

<!-- KEYWORDS: servlet, jakarta.servlet, HttpWhiteboardServletPattern, AuthFilter, manager page, CSRF, Origin, 303 See Other, escaping, Jetty 12, HttpClientFactory, HttpClient, HttpService -->

## HTTP Servlets / Manager Pages

OH 5.4 runs Jetty 12: use `jakarta.servlet.*` and `org.osgi.service.servlet.whiteboard.propertytypes.HttpWhiteboardServletName/Pattern` with `@Component(service = Servlet.class)` (5.2.x/4.3 legacy jars: `javax.servlet` + `org.osgi.service.http.whiteboard`, handled by the legacy-build revert).
The whiteboard serves HTTP and HTTPS automatically; never use the old `HttpService` or start an embedded server.
Separate a pure HTML renderer class (unit-testable without the framework) from the servlet (registry access + actions).
POST actions answer 303 See Other so a browser refresh doesn't replay them; reject cross-origin POSTs (compare `Origin` authority with `Host`).
Escape all untrusted content, never render passwords, mask e-mail addresses.

A servlet registered with `@HttpWhiteboardServletPattern` is anonymous unless it checks access itself: `AuthFilter` only covers REST resources, and API security settings like `implicitUserRole` don't apply. Add an access check to any servlet that changes state or returns secrets, and use POST for state changes, because a web page in the admin's browser can trigger a GET. Tracked for core in openhab-core#5932.

## HTTP Client

Get the client from the injected `HttpClientFactory`: the common client by default, an own one only for special TLS, proxy or connection settings.
Never stop the common client; an own client is started and stopped with its handler.
