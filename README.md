# PhD Email Agent - LangGraph Multi-Agent System

A multi-agent system built with LangGraph that automatically researches professor information, writes personalized PhD interest emails, and handles human approval before sending.

## Project Overview

This project demonstrates key concepts from **Presentation 6: Intro to LangGraph**:

- **Multi-agent workflow design** using LangGraph
- **State management** across multiple nodes
- **Conditional edges** for decision-making
- **Human-in-the-Loop (HITL)** for safety and control
- **Web scraping** using Selenium for real-world data
- **Email automation** with Gmail integration

## Architecture
```
START
  ↓
Research Professor (Node 1)
  ↓
Write Email (Node 2)
  ↓
Human Approval (Node 3)
  ↓
[Approved?]
  ↙     ↘
Send      Reject
(Node 4)  (Node 5)
  ↓         ↓
END       END
```

### Nodes Explained

1. **Research Node**: Uses Selenium to scrape Dr. Michael Zhang's information from Google Scholar and SMU website
2. **Write Email Node**: Generates a personalized email based on research findings
3. **Human Approval Node**: Shows you the email and waits for approval (HITL)
4. **Send Email Node**: Sends the email via Gmail SMTP (only if approved)
5. **Rejection Node**: Handles cases where you don't approve the email

### State Schema
```python
{
    "user_name": str,
    "user_background": str,
    "professor_info": str,
    "research_interests": str,
    "email_subject": str,
    "email_body": str,
    "human_approved": bool,
    "human_feedback": str,
    "status": str,
    "messages": list
}
```

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set Up Environment Variables

Create a `.env` file in your project directory:
```env
GMAIL_ADDRESS=your.email@gmail.com
GMAIL_APP_PASSWORD=your-16-char-app-password
OPENAI_API_KEY=sk-proj-your-openai-key-here
OPENAI_MODEL=gpt-4o-mini
PROJECT_NAME=SMU_MBAN_2026
TEST_EMAIL=Yilin.Huang@smu.ca
```

### 3. Run the Project

```bash
python phd_email_agent_openai.py
```
**Test web scraper only**:
```bash
python web_scraper.py
```

## Files

| File | Description |
|------|-------------|
| `phd_email_agent_openai.py` | - OpenAI GPT-4o-mini powered email generation |
| `web_scraper.py` | Selenium-based web scraper for professor info |
| `requirements.txt` | Python package dependencies |
| `.env` | store of OpenAI API key|
| `README.md` | This file |

## Key Concepts Demonstrated

### 1. Think in Graph
Breaking down the problem into discrete steps (nodes) connected by edges, just like making a salad step-by-step!

### 2. State Management
Data flows through the workflow, with each node reading and updating the shared state.

### 3. Conditional Edges
The workflow makes decisions based on state:
```python
def should_send_email(state):
    return "send" if state["human_approved"] else "reject"
```

### 4. Human-in-the-Loop (HITL)
Critical for safety - the system MUST get human approval before taking action.

### 5. Real-world Integration
- Web scraping with Selenium
- Email sending with Gmail SMTP
- Error handling and fallbacks
- OpenAI GPT-4o-mini for intelligent email generation

##  Customization Ideas

Want to make it more advanced? Try:

1. **OpenAI Integration**: Use AI to write better emails (DONE! See `phd_email_agent_openai.py`)
2. **Feedback Loop**: If rejected, automatically revise based on feedback
3. **Multi-Professor**: Research and compare multiple professors
4. **More Sources**: Add LinkedIn, ResearchGate, university databases
5. **Web Interface**: Create a Streamlit or Gradio UI
6. **Email Templates**: Use Jinja2 for professional templates
7. **Scheduling**: Add a node to schedule email sending for optimal time

## Example Output
```
================================================================================
PhD EMAIL AGENT - OpenAI Enhanced Version
================================================================================

 This system uses OpenAI GPT to generate sophisticated emails!

Workflow:
  1. Research Dr. Michael Zhang (Selenium web scraping)
  2. Generate personalized email (OpenAI GPT)
  3. Get your approval (Human-in-the-Loop)
  4. Send email (Gmail SMTP)

================================================================================

 Environment variables loaded successfully
   - OpenAI Model: gpt-4o-mini
   - Gmail: your.email@gmail.com
   - Test Email: Yilin.Huang@smu.ca

================================================================================
Please provide your information:
================================================================================

 Your name: Mandipa Raut
 Your email address: Mandiparaut@gmail.com
 Your background: I am an MBAN student at Saint Mary's University...
 Your research interests: I'm interested in applying data analytics...

================================================================================
EXECUTING WORKFLOW...
================================================================================

 NODE 1: Researching professor information...
 Used fallback data (scraper not installed)

 NODE 2: Writing email with OpenAI GPT...
   Using OpenAI model: gpt-4o-mini
   Generating personalized email...
   Email generated successfully!

================================================================================
HUMAN APPROVAL REQUIRED
================================================================================

EMAIL PREVIEW:
Subject: Inquiry Regarding PhD Application in Operations Management

Dear Dr. Zhang,

I hope this message finds you well...

Do you approve this email? (yes/no): yes
Email approved! Proceeding to send...

NODE 4: Sending email...
   Sending from: Mandiparaut@gmail.com
   Sending to: Yilin.Huang@smu.ca

SUCCESS! Email sent to Yilin.Huang@smu.ca

================================================================================
WORKFLOW COMPLETE
================================================================================

Final Status: SENT

Execution Log:
   Workflow started
   Used fallback data (scraper not installed)
   AI-generated email created successfully
   Email approved by human
   Email sent successfully to Yilin.Huang@smu.ca

SUCCESS! Your AI-generated email has been sent!
Check Yilin.Huang@smu.ca for the email.
```

## Troubleshooting

See `setup_instructions.md` for detailed troubleshooting guides for:
- SSL errors on Mac
- Gmail authentication issues
- Selenium/Chrome driver problems
- Google Scholar blocking
- Module not found errors
- OpenAI API errors

## Learning Resources

- [LangGraph Documentation](https://langchain-ai.github.io/langgraph/)
- [LangChain Documentation](https://python.langchain.com/)
- [Selenium Documentation](https://selenium-python.readthedocs.io/)
- [Gmail SMTP Guide](https://support.google.com/mail/answer/7126229)
- [OpenAI API Documentation](https://platform.openai.com/docs)

## Important Notes

1. **Testing Only**: Email is sent to `Yilin.Huang@smu.ca` for grading, NOT to Dr. Michael Zhang
2. **App Password**: Must use Gmail App Password, not your regular password
3. **Rate Limits**: Google Scholar may block excessive requests - add delays
4. **Mac Users**: Use `ssl._create_unverified_context()` for SSL context
5. **OpenAI Costs**: Using gpt-4o-mini costs approximately $0.01-0.02 per email

## Assignment Requirements Met

- Multi-agent/agentic workflow using LangGraph
- Node to research professor's academic information
- Node to write personalized email (with OpenAI GPT enhancement)
- Human-in-the-Loop (HITL) for approval
- Email sending functionality
- Proper state management
- Conditional edges
- Clear documentation and comments


## Acknowledgments

- Course: Agentic AI with LangChain and LangGraph
- Instructor: Michael Z
- Date: 2026.Jan-Feb

---
