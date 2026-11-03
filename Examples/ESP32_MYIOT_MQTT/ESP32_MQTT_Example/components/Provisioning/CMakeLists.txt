idf_component_register(SRCS "Provisioning.c"
                    INCLUDE_DIRS "include"
                    REQUIRES esp_wifi nvs_flash network_provisioning esp_event qrcode)
