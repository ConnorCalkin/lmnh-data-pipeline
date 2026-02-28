
# Variable Definitions
# These variables allow for flexible configuration without hardcoding values

# RDS database password - marked as sensitive to prevent exposure in logs
variable "database_password" {
  type        = string
  sensitive   = true
  description = "RDS database password"
}

# Kafka configuration variables
# These define the connection parameters for Kafka messaging system
variable "kafka_bootstrap_servers" {
  type        = string
  description = "Kafka bootstrap servers"
  default = "pkc-l6wr6.europe-west2.gcp.confluent.cloud:9092"
}

variable "kafka_security_protocol" {
  type        = string
  description = "Kafka security protocol"
  default = "SASL_SSL"
}

variable "kafka_sasl_mechanism" {
  type        = string
  description = "Kafka SASL mechanism"
  default = "PLAIN"
}

variable "kafka_username" {
  type        = string
  description = "Kafka username"
  default = "RK2BFUEPXKGZN3VL"
}

variable "kafka_password" {
  type        = string
  sensitive   = true
  description = "Kafka password"
}

variable "kafka_group" {
  type        = string
  description = "Kafka consumer group"
  default = "{connor-calkin-kafka-consumer-group}"
}

variable "kafka_auto_offset" {
  type        = string
  description = "Kafka auto offset reset"
  default = "latest"
}

variable "kafka_topic" {
  type        = string
  description = "Kafka topic name"
  default = "lmnh"
}

variable "github_token" {
  description = "GitHub personal access token"
  type        = string
  sensitive   = true
}