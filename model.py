import pandas as pd
import numpy as np
import os
import joblib
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, roc_curve, auc
import plotly.express as px
import plotly.graph_objects as go

# Store models in the root directory
MODEL_DIR = os.path.dirname(os.path.abspath(__file__))

def train_and_evaluate_models(df):
    """
    Trains pre-match prediction models, evaluates them, selects the best, and returns metrics & plots.
    Features: team1, team2, toss_winner, venue
    Target: winner
    """
    features = ['team1', 'team2', 'toss_winner', 'venue']
    target = 'winner'
    
    X = df[features]
    y = df[target]
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    models = {
        'Logistic Regression': LogisticRegression(max_iter=1000, random_state=42),
        'Random Forest': RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
    }
    
    results = {}
    best_model_name = None
    best_accuracy = 0
    best_model = None
    
    for name, model in models.items():
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        
        # Determine number of classes to handle predict_proba for binary vs multi-class gracefully
        n_classes = len(np.unique(y_test))
        if n_classes == 2:
            # Binary classification (e.g. encoded as 0 and 1)
            try:
                y_proba = model.predict_proba(X_test)[:, 1]
                fpr, tpr, _ = roc_curve(y_test, y_proba)
                roc_auc = auc(fpr, tpr)
            except:
                fpr, tpr, roc_auc = [0,1], [0,1], 0.5
        else:
            # Multi-class (each team is a class) - we skip ROC AUC calculation for simplicity in this general script
            # because ROC AUC for multi-class requires binarization.
            fpr, tpr, roc_auc = [0,1], [0,1], 0.5
            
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
            'FPR': fpr,
            'TPR': tpr,
            'ROC_AUC': roc_auc,
            'Model': model
        }
        
        if acc > best_accuracy:
            best_accuracy = acc
            best_model_name = name
            best_model = model
            
    # Save the best model
    model_path = os.path.join(MODEL_DIR, "model.pkl")
    joblib.dump(best_model, model_path)
    
    return results, best_model_name, best_model

def get_live_model():
    """Loads the trained pre-match model"""
    model_path = os.path.join(MODEL_DIR, "model.pkl")
    if os.path.exists(model_path):
        return joblib.load(model_path)
    return None

def predict_prematch_winner(model, encoders, team1, team2, toss_winner, venue):
    """
    Predicts the match winner using the pre-match model.
    """
    try:
        t1 = encoders['team1'].transform([team1])[0]
    except: t1 = 0
    try:
        t2 = encoders['team2'].transform([team2])[0]
    except: t2 = 1
    try:
        toss = encoders['toss_winner'].transform([toss_winner])[0]
    except: toss = t1
    try:
        v = encoders['venue'].transform([venue])[0]
    except: v = 0
        
    input_df = pd.DataFrame([[t1, t2, toss, v]], columns=['team1', 'team2', 'toss_winner', 'venue'])
    
    pred_encoded = model.predict(input_df)[0]
    
    # Predict Probabilities
    proba = model.predict_proba(input_df)[0]
    
    # Try to decode the winner
    try:
        predicted_winner = encoders['winner'].inverse_transform([pred_encoded])[0]
    except:
        predicted_winner = "Unknown"
        
    # The max probability
    max_prob = max(proba)
    
    return predicted_winner, max_prob

def generate_evaluation_plots(results):
    """Generates comparison plots for the models."""
    
    # 1. Metrics Comparison Bar Chart
    metrics_data = []
    for model_name, metrics in results.items():
        metrics_data.append({
            'Model': model_name,
            'Accuracy': metrics['Accuracy'],
            'Precision': metrics['Precision'],
            'Recall': metrics['Recall'],
            'F1 Score': metrics['F1 Score']
        })
    
    df_metrics = pd.DataFrame(metrics_data)
    df_metrics_melted = df_metrics.melt(id_vars='Model', var_name='Metric', value_name='Score')
    
    fig_metrics = px.bar(df_metrics_melted, x='Model', y='Score', color='Metric', barmode='group',
                         title='Model Evaluation Metrics Comparison')
    fig_metrics.update_layout(yaxis=dict(range=[0, 1]), paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    
    # 2. Confusion Matrix of Best Model or ROC (Note: ROC is skipped for multiclass in this version)
    # We will just return the metrics chart and an empty figure for ROC to not break existing UI layout
    fig_roc = go.Figure()
    fig_roc.update_layout(title='ROC Curve (Unavailable for Multi-class)', paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
    
    return fig_metrics, fig_roc
