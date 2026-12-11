# F1 Race and Driver Performance Explorer

* Group Number: B11  
* Group Member: Kaiyue Deng, Chuyi Wang, Wuduo Wu  

This project implements an F1 race and driver performance explorer using:  

- MySQL for normalized relational storage and query experiments  
- MongoDB for embedded race documents  
- Streamlit for the interactive user interface  
- Plotly for lap-time visualizations  

The dataset contains F1 race, circuit, driver, constructor, result, and lap-time data for the selected seasons.  

## 1. Project Structure  

```text
f1-project/
├── app.py
├── database/
│   ├── __init__.py
│   ├── mysql_connection.py
│   ├── mysql_queries.py
│   ├── mongo_connection.py
│   └── mongo_queries.py
├── mongodb/
│   ├── __init__.py
│   ├── create_indexes.py
│   └── import_to_mongodb.py
├── sql/
│   ├── schema.sql
│   └── data.sql
├── experiments/
├── data/
├── .env.example
├── requirements.txt
├── F1_Project_Report.pdf
└── README.md
```

## 2. Prerequisites  
Before running the project, install:  
- Python 3.10 or later
- MySQL Server 8.0 or later
- MongoDB Community Server
- Git
- (Optional) Run the following script to install requirements:
```
pip install -r requirements.txt 
```


## 3. Configure Environment Variables
- Copy ```.env.example``` to a new file ```.env```
- Edit the credentials in ```.env``` with the credentials of your database.


## 4. MySQL
- Start MySQL
- Execute the scripts in the order ```sql/schema.sql```, ```sql/data.sql```
- Verify that the tables are created  
   ```SQL
    USE f1_project;

    SHOW TABLES;
   ```
   Expect **6** tables in the output.


## 5. MongoDB
- Start MongoDB
- Create MongoDB indexes using
```
python -m mongodb.create_indexes
```
Running this command again is safe because existing indexes will be reused.
- Import MySQL Data into MongoDB
```
python -m mongodb.import_to_mongodb
```
Run this command again will upsert race documents, so only need to run when data in MySQL has changed.

## 6. Finally, Streamlit!
- From project root directory, run the following command:  
When re-running the project, only this command needs to run again.
```
streamlit run app.py
```


## 7. Reproduce the Index Experiments 
Apart from the Streamlit App, this section has instructions of reproducing the experiments
1. Open MySQL.
2. Make sure ```sql/schema.sql``` and ```sql/data.sql``` are loaded.
3. Execute each baseline and candidate-index phase separately.
4. For EXPLAN ANALYZE experiments in Q6, Run either ```EXPLAIN``` or ```EXPLAN ANALYZE```
5. Remove experimental indexes after each comparison.
---


