FROM gradle:8.5-jdk17 AS build

WORKDIR /app

COPY build.gradle .
COPY src ./src

RUN gradle build -x test

FROM openjdk:17-jre-slim

WORKDIR /app

COPY --from=build /app/build/libs/*.jar app.jar

EXPOSE 5002

ENTRYPOINT ["java", "-jar", "app.jar"]

