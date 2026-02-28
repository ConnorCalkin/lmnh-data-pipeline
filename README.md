# LMNH Kiosk Data Pipeline

## Automating Visitor Insights & Safety for the Liverpool Museum of Natural History
This project establishes an end-to-end data ecosystem for the Liverpool Museum of Natural History (LMNH). By transforming raw "Smiley Face" kiosk data into actionable insights, this pipeline enables museum staff to transition from manual, delayed reporting to real-time, data-driven decision-making.

### Stakeholders
| Stakeholder | Role | Primary Objective |
| :--- | :--- | :--- |
| Angela Millay | Exhibitions Manager | Transition from manual surveys to near real-time exhibition performance tracking to improve visitor engagement KPIs. |
| Rita Pelkman | Head of Security | Utilize location-based data to identify "hotspots" for assistance and emergencies to optimize staff patrol routes. |

## Technologies Used

This project implements an ETL pipeline:

- **Extract**: Historical data is extracted from **AWS S3** buckets, while realtime data is streamed from **Apache Kafka** 

- **Transform**: Data is cleaned and transformed in **Python**

- **Load**: Data is loaded onto and **AWS RDS** running a **PostgreSQL** database.

- **Hosting**: The pipeline is hosted on an **AWS EC2** instance

- **Visualisation**: Visualisations have been created both using **Jupyter Notebooks** as well as **Tableau**

## Installation and setup

1. Clone the repository

```
git clone https://github.com/ConnorCalkin/lmnh-data-pipeline.git
```

2. Install dependencies

```
pip install -r requirements.txt
```

3. For the realtime pipeline, in the folder terraform, create a .tfvars file in this format

```
database_password = your_database_password
kafka_password = password_for_your_kafka_cluster
github_token = github_personal_access_token
```

4. For the historical pipeline, create a .env file at the root of the project in this format

```
BUCKET_NAME = s3_bucket_name
ACCESS_KEY= aws_access_key
SECRET_ACCESS_KEY= aws_secret_access_key
```

5. Update the variables.tf file to include the rest of your kafka credentials

## Usage

### Realtime kafka pipeline

To run the kafka pipeline, you will need to have terraform and the aws cli installed, with an access key and a secret access key configured.


Once you have done this, you will need to navigate to the terraform folder and run

```
terraform init
terraform apply
```

It will then show you a plan of all of the resources it wants to create, just type 'yes' and it will automatically create all of the AWS services that are needed and automatically start running the pipeline.

### Historical data pipeline

Now that you have the database set up, you can run:

```
python3 pipeline/pipeline.py
```

to get all historical files from the s3 bucket, and upload them to the database