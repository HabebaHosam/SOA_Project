# MediBook webapp (JSP + Servlets, Tomcat 10.x)

Phase 1 pages: register.jsp, login.jsp, index.jsp, slots.jsp (+ error.jsp).
Settings (service URLs, team number T): src/main/resources/config.properties

## Run
1. Start MySQL and the Flask services (at least Doctor 5002 and Patient 5004).
2. `mvn clean package` -> target/medibook.war
3. Copy medibook.war into Tomcat's `webapps/` folder and start Tomcat 10.x (Java 11+).
4. Open http://localhost:8080/medibook/
