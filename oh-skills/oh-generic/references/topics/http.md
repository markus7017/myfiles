# HTTP Servlets and Manager Pages

<!-- KEYWORDS: servlet, jakarta.servlet, HttpWhiteboardServletPattern, AuthFilter, manager page, CSRF, Origin, 303 See Other, escaping, Jetty 12 -->

## HTTP Servlets / Manager Pages

OH 5.4 runs Jetty 12: use `jakarta.servlet.*` and `org.osgi.service.servlet.whiteboard.propertytypes.HttpWhiteboardServletName/Pattern` with `@Component(service = Servlet.class)` (5.2.x/4.3 legacy jars: `javax.servlet` + `org.osgi.service.http.whiteboard`, handled by the legacy-build revert).
The whiteboard serves HTTP and HTTPS automatically.
Separate a pure HTML renderer class (unit-testable without the framework) from the servlet (registry access + actions).
POST actions answer 303 See Other so a browser refresh doesn't replay them; reject cross-origin POSTs (compare `Origin` authority with `Host`).
Escape all untrusted content, never render passwords, mask e-mail addresses.

A servlet registered with `@HttpWhiteboardServletPattern` is anonymous unless it checks access itself: `AuthFilter` only covers REST resources, and API security settings like `implicitUserRole` don't apply. Add an access check to any servlet that changes state or returns secrets, and use POST for state changes, because a web page in the admin's browser can trigger a GET. Tracked for core in openhab-core#5932.
