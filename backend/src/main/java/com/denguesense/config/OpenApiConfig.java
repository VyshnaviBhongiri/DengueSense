package com.denguesense.config;

import io.swagger.v3.oas.models.OpenAPI;
import io.swagger.v3.oas.models.info.Contact;
import io.swagger.v3.oas.models.info.Info;
import io.swagger.v3.oas.models.info.License;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class OpenApiConfig {

    @Bean
    public OpenAPI denguesenseOpenAPI() {
        return new OpenAPI()
                .info(new Info()
                        .title("DengueSense API")
                        .description("""
                                REST API for the DengueSense Public Health Surveillance Platform.
                                
                                This API exposes validated dengue event data and regional daily aggregates
                                produced by the Spark Structured Streaming pipeline.
                                
                                **Note:** All data is demonstration / synthetic unless official provenance
                                is explicitly verified. This platform is not a clinical decision-support system.
                                """)
                        .version("0.1.0")
                        .contact(new Contact()
                                .name("DengueSense Portfolio Project")
                                .url("https://github.com/yourusername/DengueSense"))
                        .license(new License().name("MIT")));
    }
}
