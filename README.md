# AI Job Application Assistant

An intelligent automation system that streamlines the job application process using AI agents. Upload your CV, provide job URLs, and let the system automatically research companies, apply to positions, and gather interview insights.

## Table of Contents

- [Motivation and Background](#motivation-and-background)
- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [Architecture](#architecture)
- [Future Plans](#future-plans)
- [API Endpoints](#api-endpoints)
- [Configuration](#configuration)
- [Contributing](#contributing)
- [License](#license)

## Motivation and Background

The job application process is time-consuming and repetitive. Job seekers often spend hours researching companies, tailoring applications, and preparing for interviews. This project addresses these challenges by creating an AI-powered system that automates multiple aspects of the job search process.

**Key Problems Solved:**
- **Manual Research Overhead**: Automatically research company culture, values, and interview processes
- **Repetitive Application Tasks**: Streamline job applications with intelligent form filling
- **Information Gathering**: Collect insights about phone screen experiences and company insights
- **Time Management**: Run multiple research tasks concurrently to save time

## Screenshots

[Watch Demo Version](https://x.com/Valerii__Ov/status/1965966258966614016)

<p align="center">
  <img src="screenshot.png" alt="Image 1" width="75%"/>
</p>

## Features

### 🤖 **Multi-Agent Orchestration**
- **Resume Extraction Agent**: Automatically parses and extracts information from uploaded CVs
- **Auto-Apply Agent**: Intelligently fills out job application forms using CV data
- **Culture Research Agent**: Researches company culture, values, and work environment
- **LinkedIn Agent**: Gathers professional insights and company information from LinkedIn
- **Phone Screen Agent**: Researches interview experiences and preparation tips

### ⚡ **Concurrent Processing**
- **Parallel Execution**: All agents run simultaneously for maximum efficiency
- **Browser Session Reuse**: Optimized browser management for faster execution

### 🔧 **Technical Features**
- **Browser Automation**: Powered by browser-use for intelligent web interaction


### 📊 **Data Management**
- **Structured Results**: JSON-formatted outputs for easy processing
- **Application Tracking**: Store and retrieve application results
- **Company Profiles**: Maintain company research data
- **Session Persistence**: Maintain state across browser sessions

## Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Modern web browser (Chrome/Chromium recommended)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone git@github.com:Valerii3/hackathon69.git
   cd hackathon69
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Create .env file with your API keys
   OPENAI_API_KEY=your_openai_api_key_here
   ANTHROPIC_API_KEY=your_anthropic_api_key_here
   ```

5. **Run the application**
   ```bash
   python run_web_app.py
   ```

6. **Access the web interface**
   Open your browser and navigate to `http://localhost:8000`

## Usage

### Web Interface

1. **Upload CV**: Drag and drop your PDF resume or click to select
2. **Add Job URLs**: Enter one or more job application URLs
3. **Start Agents**: Click "Start Agents" to begin the automation process
4. **Monitor Progress**: Watch real-time updates as agents complete their tasks
5. **Review Results**: View comprehensive results from all agents

### Programmatic Usage

```python
from src.backend.agents.agent_manager import SimpleInternshipOrchestrator
import asyncio

async def main():
    # Initialize orchestrator with CV path
    orchestrator = SimpleInternshipOrchestrator("path/to/your/cv.pdf")
    
    # Run all agents concurrently
    results = await orchestrator.run_all(
        job_url="https://example.com/job-posting",
        companies=["Company Name"]
    )
    
    # Process results
    for result in results:
        print(f"Agent: {result['agent']}")
        print(f"Result: {result['result']}")

asyncio.run(main())
```

### Agent Architecture

- **Orchestrator Pattern**: Central coordinator manages all agents
- **Tool Binding**: CV-specific tools bound to each agent instance
- **Async Execution**: Concurrent agent execution for optimal performance
- **Error Isolation**: Individual agent failures don't affect others

## Future Plans

### 📧 **Email Monitoring Agent**
- **Automated Email Checking**: Monitor application-related emails for responses, interview invitations, and status updates
- **Response Tracking**: Track application status changes and follow-up requirements

### 📱 **WhatsApp Notification System**
- **Real-time Updates**: Send WhatsApp messages for important job application updates

### 🔍 **Job Aggregator Agent**
- **Multi-Platform Monitoring**: Monitor job boards like LinkedIn, Indeed, Glassdoor and filter only relevant ones based on your profules, skills and preferences.
- **Duplicate Detection**: Avoid applying to the same position across different platforms

### 🔗 **Integration Enhancements**
- **Calendar Integration**: Sync interview schedules with Google Calendar or Outlook
- **Cover Letter Generation**: Automated cover letter creation tailored to specific positions
