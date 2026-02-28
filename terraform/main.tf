# Terraform Configuration for AWS Infrastructure
# This configuration sets up RDS PostgreSQL, EC2 instance, and Secrets Manager

# Configure the AWS Provider
# Specifies the region where all resources will be created
provider "aws" {
  region = "eu-west-2"
}

# Security Group for RDS Instance
# Controls network access to the PostgreSQL database
resource "aws_security_group" "c22-connor-rds-sg" {
  name        = "c22-connor-rds-sg"
  description = "Allow PostgreSQL from VPC"
  vpc_id      = "vpc-03f0d39570fbaa750"

  # Allow inbound PostgreSQL traffic from within the VPC
  ingress {
    description = "PostgreSQL from VPC"
    from_port   = 5432
    to_port     = 5432
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/16"]
  }

  # Allow all outbound traffic
  egress {
    description = "Allow all outbound"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "c22-connor-rds-sg"
  }
}

# DB Subnet Group
# Defines which subnets the RDS instance can be placed in
resource "aws_db_subnet_group" "c22-connor-db-subnet-group" {
  name       = "c22-connor-db-subnet-group"
  subnet_ids = ["subnet-046ec8b4e41d59ea8", "subnet-0cfeaca0e941dea5b"]

  tags = {
    Name = "c22-connor-db-subnet-group"
  }
}

# RDS PostgreSQL Database Instance
# Creates a managed PostgreSQL database for the application
resource "aws_db_instance" "c22-connor-postgres-db" {
  identifier             = "c22-connor-postgres-db"
  engine                 = "postgres"
  instance_class         = "db.t3.micro"
  allocated_storage      = 20
  db_name                = "museum"
  username               = "postgres"
  password               = var.database_password
  db_subnet_group_name   = aws_db_subnet_group.c22-connor-db-subnet-group.name
  vpc_security_group_ids = [aws_security_group.c22-connor-rds-sg.id]
  publicly_accessible    = true
  skip_final_snapshot    = true

  tags = {
    Name = "c22-connor-postgres-db"
  }
}

# Security Group for EC2 Instance
# Controls SSH access to the EC2 instance
resource "aws_security_group" "c22-connor-ec2-sg" {
  name        = "c22-connor-ec2-sg"
  description = "Allow SSH access"
  vpc_id      = "vpc-03f0d39570fbaa750"

  # Allow SSH access from specific IP address
  ingress {
    description = "SSH from my IP"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["84.71.51.51/32"]
  }

  # Allow all outbound traffic
  egress {
    description = "Allow all outbound"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "c22-connor-ec2-sg"
  }
}

# Secrets Manager Secret
# Creates a secret to store application configuration securely
resource "aws_secretsmanager_secret" "c22-connor-app-secrets" {
  name        = "c22-connor-app-secrets"
  description = "Application secrets for RDS and Kafka"
}

# Secrets Manager Secret Version
# Stores the actual secret values including database and Kafka credentials
resource "aws_secretsmanager_secret_version" "c22-connor-app-secrets" {
  secret_id = aws_secretsmanager_secret.c22-connor-app-secrets.id
  secret_string = jsonencode({
    DATABASE_USERNAME = aws_db_instance.c22-connor-postgres-db.username
    DATABASE_PASSWORD = var.database_password
    DATABASE_HOST     = aws_db_instance.c22-connor-postgres-db.address
    DATABASE_PORT     = tostring(aws_db_instance.c22-connor-postgres-db.port)
    DATABASE_NAME     = aws_db_instance.c22-connor-postgres-db.db_name
    BOOTSTRAP_SERVERS = var.kafka_bootstrap_servers
    SECURITY_PROTOCOL = var.kafka_security_protocol
    SASL_MECHANISM    = var.kafka_sasl_mechanism
    USERNAME          = var.kafka_username
    PASSWORD          = var.kafka_password
    GROUP             = var.kafka_group
    AUTO_OFFSET       = var.kafka_auto_offset
    TOPIC             = var.kafka_topic
  })
}

# IAM Role for EC2 Instance
# Allows the EC2 instance to assume this role and access AWS services
resource "aws_iam_role" "c22-connor-ec2-role" {
  name = "c22-connor-ec2-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
      }
    ]
  })
}

# IAM Policy for Secrets Manager Access
# Grants permission to read secrets from Secrets Manager
resource "aws_iam_policy" "c22-connor-secrets-policy" {
  name        = "c22-connor-secrets-policy"
  description = "Allow EC2 to read secrets from Secrets Manager"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "secretsmanager:GetSecretValue"
        Effect = "Allow"
        Resource = aws_secretsmanager_secret.c22-connor-app-secrets.arn
      }
    ]
  })
}

# IAM Role Policy Attachment
# Attaches the secrets policy to the EC2 role
resource "aws_iam_role_policy_attachment" "c22-connor-secrets-attachment" {
  role       = aws_iam_role.c22-connor-ec2-role.name
  policy_arn = aws_iam_policy.c22-connor-secrets-policy.arn
}

# IAM Instance Profile
# Allows the EC2 instance to use the IAM role
resource "aws_iam_instance_profile" "c22-connor-ec2-profile" {
  name = "c22-connor-ec2-profile"
  role = aws_iam_role.c22-connor-ec2-role.name
}

# EC2 Instance
# Creates a compute instance that runs the pipeline application
resource "aws_instance" "c22-connor-ec2-instance" {
  ami                    = "ami-0acc77abdfc7ed5a6"
  instance_type          = "t3.micro"
  key_name               = "c22-connor-key-pair"
  vpc_security_group_ids = [aws_security_group.c22-connor-ec2-sg.id]
  subnet_id              = "subnet-046ec8b4e41d59ea8"
  iam_instance_profile   = aws_iam_instance_profile.c22-connor-ec2-profile.name
  associate_public_ip_address = true
  # User data script runs on instance launch
  # Sets up Python environment, clones repository, and starts the pipeline service
  user_data = <<-EOF
              #!/bin/bash
              yum update -y
              yum install -y python3 python3-pip git
              pip3 install boto3
              cd /home/ec2-user
              git clone https://ConnorCalkin:${var.github_token}@github.com/ConnorCalkin/Coursework-Advanced-Data-Week-1.git repo
              cd repo
              pip3 install -r requirements.txt
              cd pipeline
              cat > /etc/systemd/system/pipeline.service <<SERVICE
              [Unit]
              Description=Pipeline Service
              After=network.target

              [Service]
              Type=simple
              User=ec2-user
              WorkingDirectory=/home/ec2-user/repo/pipeline
              ExecStart=/usr/bin/python3 pipeline_kafka.py
              Restart=always

              [Install]
              WantedBy=multi-user.target
              SERVICE
              systemctl daemon-reload
              systemctl enable pipeline.service
              systemctl start pipeline.service
              EOF

  tags = {
    Name = "c22-connor-ec2-instance"
  }
}

# Output the Secrets Manager ARN
# This can be used to reference the secret from other systems
output "secret_arn" {
  description = "ARN of the secrets manager secret"
  value       = aws_secretsmanager_secret.c22-connor-app-secrets.arn
}