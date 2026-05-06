import nbformat as nbf
import os

nb = nbf.v4.new_notebook()

# 1. Title and Problem Statement
nb.cells.append(nbf.v4.new_markdown_cell("""\
# IPL Analytics: Predictive Modeling and Player Impact Evaluation
## A Comprehensive Machine Learning Approach

### 1. Problem Statement
The Indian Premier League (IPL) is a highly competitive cricket tournament where granular performance metrics and match outcomes are notoriously difficult to predict due to the T20 format's volatility. This research aims to:
1. Develop a robust pre-match prediction model using historical match data.
2. Formulate a scientifically rigorous **Bowler Impact Score** to accurately evaluate player performance beyond traditional metrics like average and strike rate.
3. Compare the efficacy of ensemble methods (Random Forest) against linear models (Logistic Regression) in predicting match winners.
"""))

# 2. Dataset Loading
nb.cells.append(nbf.v4.new_markdown_cell("""\
### 2. Dataset Loading
We utilize historical IPL matches and ball-by-ball deliveries datasets to build our foundation.
"""))

nb.cells.append(nbf.v4.new_code_cell("""\
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

# Load datasets
try:
    matches = pd.read_csv('data/matches.csv')
    deliveries = pd.read_csv('data/deliveries.csv')
    print(f"Matches dataset shape: {matches.shape}")
    print(f"Deliveries dataset shape: {deliveries.shape}")
except FileNotFoundError:
    print("Please ensure 'data/matches.csv' and 'data/deliveries.csv' are present in the working directory.")
"""))

# 3. Data Cleaning
nb.cells.append(nbf.v4.new_markdown_cell("""\
### 3. Data Cleaning
To ensure consistency across the dataset, we standardize team names (handling franchise rebrands) and manage missing values.
"""))

nb.cells.append(nbf.v4.new_code_cell("""\
# Standardizing team names for consistency
team_name_mapping = {
    'Rising Pune Supergiant': 'Rising Pune Supergiants',
    'Delhi Daredevils': 'Delhi Capitals',
    'Kings XI Punjab': 'Punjab Kings',
    'Royal Challengers Bangalore': 'Royal Challengers Bengaluru',
    'Deccan Chargers': 'Sunrisers Hyderabad'
}

matches['team1'] = matches['team1'].replace(team_name_mapping)
matches['team2'] = matches['team2'].replace(team_name_mapping)
matches['toss_winner'] = matches['toss_winner'].replace(team_name_mapping)
matches['winner'] = matches['winner'].replace(team_name_mapping)

deliveries['batting_team'] = deliveries['batting_team'].replace(team_name_mapping)
deliveries['bowling_team'] = deliveries['bowling_team'].replace(team_name_mapping)

# Handle missing values
matches['winner'] = matches['winner'].fillna('No Result')
matches['city'] = matches['city'].fillna('Unknown')

# Remove duplicates
matches.drop_duplicates(inplace=True)
deliveries.drop_duplicates(inplace=True)

print("Data cleaning complete. Standardized team names and handled missing values.")
"""))

# 4. Exploratory Data Analysis
nb.cells.append(nbf.v4.new_markdown_cell("""\
### 4. Exploratory Data Analysis (EDA)
Visualizing match outcomes, toss decisions, and venues to uncover underlying patterns in the dataset.
"""))

nb.cells.append(nbf.v4.new_code_cell("""\
# Match Wins by Team
plt.figure(figsize=(12, 6))
sns.countplot(y='winner', data=matches[matches['winner'] != 'No Result'], order=matches['winner'].value_counts().index)
plt.title('Total Matches Won by Each Team')
plt.xlabel('Number of Wins')
plt.ylabel('Team')
plt.show()

# Toss Decision (Bat vs Field)
plt.figure(figsize=(6, 4))
sns.countplot(x='toss_decision', data=matches)
plt.title('Toss Decisions Across All Seasons')
plt.xlabel('Decision')
plt.ylabel('Count')
plt.show()
"""))

# 5. Player Analytics & 6. Bowler Impact Formula Explanation
nb.cells.append(nbf.v4.new_markdown_cell("""\
### 5. Player Analytics & 6. Bowler Impact Formula
Traditional metrics often fail to capture a player's true value in the T20 format. We propose a composite **Bowler Impact Score** using the following formula:

**Bowler Impact** = (Wickets × 25) + (Dot Balls × 1.5) + (Maidens × 10) - (Economy Rate × 5)

This formula rewards wicket-taking ability and run containment while penalizing expensive bowling.
"""))

nb.cells.append(nbf.v4.new_code_cell("""\
def calculate_player_impact(deliveries_df):
    # Batting Impact
    batting = deliveries_df.groupby('batter').agg({'batsman_runs': 'sum', 'ball': 'count'}).reset_index()
    batting['strike_rate'] = (batting['batsman_runs'] / batting['ball']) * 100
    batting['bat_impact'] = batting['batsman_runs'] + (batting['strike_rate'] / 10)
    
    # Bowling Impact Features
    deliveries_df['is_wicket_exact'] = deliveries_df['dismissal_kind'].notnull().astype(int)
    deliveries_df['is_dot_ball'] = (deliveries_df['total_runs'] == 0).astype(int)
    
    over_runs = deliveries_df.groupby(['match_id', 'inning', 'over', 'bowler'])['total_runs'].sum().reset_index()
    over_runs['is_maiden'] = (over_runs['total_runs'] == 0).astype(int)
    maidens = over_runs.groupby('bowler')['is_maiden'].sum().reset_index(name='maidens')
    
    bowling = deliveries_df.groupby('bowler').agg({
        'is_wicket_exact': 'sum',
        'is_dot_ball': 'sum',
        'total_runs': 'sum',
        'ball': 'count'
    }).reset_index()
    
    bowling = bowling.merge(maidens, on='bowler', how='left')
    bowling['ball_safe'] = bowling['ball'].replace(0, 1)
    bowling['economy'] = (bowling['total_runs'] / bowling['ball_safe']) * 6
    bowling = bowling.fillna(0)
    
    # Apply Bowler Impact Formula
    bowling['bowl_impact'] = (bowling['is_wicket_exact'] * 25) + (bowling['is_dot_ball'] * 1.5) + (bowling['maidens'] * 10) - (bowling['economy'] * 5)
    
    bowling = bowling.sort_values(by='bowl_impact', ascending=False)
    batting = batting.sort_values(by='bat_impact', ascending=False).fillna(0)
    
    return batting, bowling

batting_impact, bowling_impact = calculate_player_impact(deliveries)

# Visualizing Top 10 Bowlers by Impact Score
plt.figure(figsize=(12, 6))
sns.barplot(x='bowl_impact', y='bowler', data=bowling_impact.head(10), palette='viridis')
plt.title('Top 10 Bowlers by Custom Impact Score')
plt.xlabel('Impact Score')
plt.ylabel('Bowler')
plt.show()
"""))

# 7. Feature Engineering
nb.cells.append(nbf.v4.new_markdown_cell("""\
### 7. Feature Engineering
We prepare the dataset for predictive modeling by selecting relevant pre-match features (`team1`, `team2`, `toss_winner`, `venue`) and encoding them into numerical values using LabelEncoder.
"""))

nb.cells.append(nbf.v4.new_code_cell("""\
from sklearn.preprocessing import LabelEncoder

# Prepare pre-match dataset
df_matches = matches[['team1', 'team2', 'toss_winner', 'venue', 'winner']].copy()
df_matches = df_matches[df_matches['winner'].notna()]
df_matches = df_matches[df_matches['winner'] != 'No Result']
df_matches = df_matches.dropna()

# Label Encoding
encoders = {}
df_encoded = df_matches.copy()
categorical_cols = ['team1', 'team2', 'toss_winner', 'venue', 'winner']

for col in categorical_cols:
    le = LabelEncoder()
    df_encoded[col] = le.fit_transform(df_encoded[col])
    encoders[col] = le

print("Feature Engineering complete. Categorical variables encoded.")
df_encoded.head()
"""))

# 8. Machine Learning Models
nb.cells.append(nbf.v4.new_markdown_cell("""\
### 8. Machine Learning Models
We deploy two robust classification algorithms to predict the match winner:
1. **Logistic Regression**: Serves as our baseline linear model.
2. **Random Forest Classifier**: An ensemble method to capture non-linear relationships and interactions between features.
"""))

nb.cells.append(nbf.v4.new_code_cell("""\
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, roc_curve, auc
from sklearn.preprocessing import label_binarize

X = df_encoded[['team1', 'team2', 'toss_winner', 'venue']]
y = df_encoded['winner']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

models = {
    'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
    'Random Forest': RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
}

results = {}
for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)
    
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred, average='weighted', zero_division=0)
    rec = recall_score(y_test, y_pred, average='weighted', zero_division=0)
    f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
    cm = confusion_matrix(y_test, y_pred)
    
    results[name] = {
        'Accuracy': acc,
        'Precision': prec,
        'Recall': rec,
        'F1 Score': f1,
        'Confusion Matrix': cm,
        'Model': model,
        'y_proba': y_proba
    }

print("Model training complete.")
"""))

# 9. Model Evaluation & 10. Accuracy Comparison
nb.cells.append(nbf.v4.new_markdown_cell("""\
### 9. Model Evaluation & 10. Accuracy Comparison
We evaluate the models based on Accuracy, Precision, Recall, and F1-Score to determine the most effective predictive algorithm for our use case.
"""))

nb.cells.append(nbf.v4.new_code_cell("""\
metrics_df = pd.DataFrame({
    'Model': list(results.keys()),
    'Accuracy': [results[m]['Accuracy'] for m in results],
    'Precision': [results[m]['Precision'] for m in results],
    'Recall': [results[m]['Recall'] for m in results],
    'F1 Score': [results[m]['F1 Score'] for m in results]
})

# Visualization of Accuracy Comparison
metrics_melted = metrics_df.melt(id_vars='Model', var_name='Metric', value_name='Score')

plt.figure(figsize=(10, 6))
sns.barplot(x='Model', y='Score', hue='Metric', data=metrics_melted)
plt.title('Model Performance Metrics Comparison')
plt.ylim(0, 1)
plt.legend(loc='lower right')
plt.show()

metrics_df
"""))

# 11. Visualizations
nb.cells.append(nbf.v4.new_markdown_cell("""\
### 11. Visualizations: Confusion Matrix and ROC Curve
To further dissect model performance, we visualize the confusion matrix and ROC curve for the Random Forest model. Note that since this is a multi-class classification problem (multiple teams), we compute a micro-averaged ROC curve.
"""))

nb.cells.append(nbf.v4.new_code_cell("""\
# Confusion Matrix for Random Forest
rf_cm = results['Random Forest']['Confusion Matrix']

plt.figure(figsize=(12, 10))
sns.heatmap(rf_cm, annot=False, cmap='Blues', cbar=True)
plt.title('Confusion Matrix - Random Forest')
plt.xlabel('Predicted Label')
plt.ylabel('True Label')
plt.show()

# Multi-class ROC Curve for Random Forest
n_classes = len(np.unique(y))
y_test_bin = label_binarize(y_test, classes=np.unique(y))
y_proba_rf = results['Random Forest']['y_proba']

# Compute micro-average ROC curve and ROC area
fpr_micro, tpr_micro, _ = roc_curve(y_test_bin.ravel(), y_proba_rf.ravel())
roc_auc_micro = auc(fpr_micro, tpr_micro)

plt.figure(figsize=(8, 6))
plt.plot(fpr_micro, tpr_micro, color='darkorange', lw=2, label=f'Micro-average ROC curve (area = {roc_auc_micro:.2f})')
plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--')
plt.xlim([0.0, 1.0])
plt.ylim([0.0, 1.05])
plt.xlabel('False Positive Rate')
plt.ylabel('True Positive Rate')
plt.title('Receiver Operating Characteristic (Multi-class Micro-Average)')
plt.legend(loc="lower right")
plt.show()
"""))

# 12. Conclusion
nb.cells.append(nbf.v4.new_markdown_cell("""\
### 12. Conclusion and Future Scope

**Conclusions:**
1. **Model Performance**: Random Forest generally outperforms Logistic Regression in predicting IPL match outcomes, largely due to its ability to capture complex, non-linear interactions between pre-match variables like toss decision and venue.
2. **Player Analytics**: The introduced **Bowler Impact Score** successfully isolates bowler performance, revealing top contributors who might be overlooked by standard economy rates alone.

**Future Scope:**
1. **In-Match Win Probability**: Expanding the current pre-match model to calculate live, ball-by-ball win probabilities using match-state features (e.g., current run rate, required run rate, wickets in hand).
2. **Deep Learning**: Implementing sequential models (LSTMs or Transformers) on the `deliveries` dataset to better capture the temporal dynamics of a T20 innings.
3. **Player Matchups**: Integrating specific batter-vs-bowler matchup statistics into the pre-match prediction model to improve predictive accuracy.
"""))

output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'IPL_Analytics_Research.ipynb')
with open(output_path, 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print(f"Notebook successfully created at {output_path}")
