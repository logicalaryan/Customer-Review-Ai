# 🔄 Customer Feedback Intelligence System: Workflow

This document explains exactly how a piece of feedback travels through our system, from the moment a customer submits it to the moment our team reads the final report. 

We have included a visual diagram and a step-by-step explanation using simple words.

## 🗺️ Visual Workflow Map

Below is a diagram showing the path of the data. (If your markdown viewer supports Mermaid, you will see a nice flowchart!)

```mermaid
graph TD
    A[Customer Submits Review] --> B(FastAPI: /analyze-feedback)
    
    subgraph "AI Core (The Agents)"
    B --> C{Review Text}
    C --> D[Sentiment Agent]
    C --> E[Topic Clustering Agent]
    C --> F[Urgency Classifier]
    
    D -.->|Mood| G[Insight Generator]
    E -.->|Topic| G
    F -.->|Priority| G
    end
    
    G --> H[Final Summary Report]
    H --> I(Team Dashboard /top-issues)
```

## 🚶‍♂️ Step-by-Step Journey of a Review

Let's imagine the exact journey of a single customer review to see how the system works in real life:

### 1. The Starting Point (Input)
*   **What happens**: A customer gets frustrated and writes: *"The app crashed when I tried to pay for my cart! Fix it!"*
*   **Where it goes**: This review is sent to our system's front door via the **FastAPI Endpoint** (specifically the `/analyze-feedback` route).

### 2. The Hand-off
*   **What happens**: The API (our digital waiter) receives the message and immediately hands it over to our three specialized AI Agents so they can all read it at the same time.

### 3. The Three Workers (Parallel Processing)
Our three AI workers get to work simultaneously:
*   **Sentiment Agent**: Reads the text and stamps it as 😡 **Negative**.
*   **Topic Clustering Agent**: Reads the text and categorizes it under 🛒 **Payment/Checkout Issue**.
*   **Urgency Classifier**: Reads the text, sees the word "pay" and "crash", and stamps it as 🚨 **High Urgency** (because money is involved!).

### 4. The Boss Reviews the Work
*   **What happens**: The **Insight Generator** (the boss agent) collects the stamps from the three workers.
*   **The Result**: It looks at the tags [Negative, Payment Issue, High Urgency] and uses its AI brain to write a clear, human-readable summary: *"Critical issue: A user experienced an app crash during checkout. Immediate attention required to prevent revenue loss."*

### 5. The Final Output
*   **What happens**: The system saves this final summary.
*   **Where it goes**: When the engineering or product team checks the `/top-issues` door tomorrow morning, this report is sitting right at the very top of their list, ready to be fixed!
