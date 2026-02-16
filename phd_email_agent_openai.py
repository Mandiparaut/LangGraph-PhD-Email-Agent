"""
PhD Email Agent with OpenAI Integration
========================================
This enhanced version uses OpenAI GPT to generate sophisticated,
personalized emails based on professor research.

Features:
- Real web scraping with Selenium
- AI-generated emails using OpenAI GPT
- Human approval (HITL)
- Gmail sending
- Environment variable configuration
"""

import os
from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
import operator

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

# Import OpenAI
from openai import OpenAI

# Import web scraper
try:
    from web_scraper import get_professor_info, format_professor_info
    SCRAPER_AVAILABLE = True
except ImportError:
    SCRAPER_AVAILABLE = False
    print("Web scraper not available. Install selenium and webdriver-manager.")


# =============================================================================
# OPENAI CLIENT SETUP
# =============================================================================

def get_openai_client():
    """
    Initialize OpenAI client with API key from environment
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OpenAI API key not found! "
            "Please set OPENAI_API_KEY in your .env file"
        )
    return OpenAI(api_key=api_key)


# =============================================================================
# STATE DEFINITION
# =============================================================================

class EmailAgentState(TypedDict):
    """State that flows through the workflow"""
    user_input: str
    user_name: str
    user_email: str
    user_background: str
    user_research_interests: str
    professor_info: str
    research_interests: str
    publications: list
    email_subject: str
    email_body: str
    human_approved: bool
    human_feedback: str
    status: str
    messages: Annotated[list, operator.add]


# =============================================================================
# NODE 1: RESEARCH PROFESSOR
# =============================================================================

def research_professor_node(state: EmailAgentState) -> EmailAgentState:
    """
    Research Dr. Michael Zhang using web scraping
    """
    print("\nNODE 1: Researching professor information...")
    print("Using Selenium to scrape Google Scholar and SMU website...")
    
    if SCRAPER_AVAILABLE:
        try:
            # Use real web scraping
            info = get_professor_info()
            professor_info = format_professor_info(info)
            
            # Extract structured data
            research_interests = ""
            if info['google_scholar'].get('research_interests'):
                research_interests = "\n".join(info['google_scholar']['research_interests'])
            
            publications = info['google_scholar'].get('publications', [])
            
            state["professor_info"] = professor_info
            state["research_interests"] = research_interests
            state["publications"] = publications
            state["messages"].append("Successfully scraped professor information")
            
            print(f"Found {len(publications)} publications")
            print(f"Found {len(info['google_scholar'].get('research_interests', []))} research interests")
            
        except Exception as e:
            print(f"Scraping failed: {e}. Using fallback data.")
            state["professor_info"] = get_fallback_professor_info()
            state["research_interests"] = get_fallback_research_interests()
            state["publications"] = get_fallback_publications()
            state["messages"].append(f"Used fallback data (scraping failed)")
    else:
        state["professor_info"] = get_fallback_professor_info()
        state["research_interests"] = get_fallback_research_interests()
        state["publications"] = get_fallback_publications()
        state["messages"].append("Used fallback data (scraper not installed)")
    
    state["status"] = "research_complete"
    return state


def get_fallback_professor_info():
    """Fallback data if scraping fails"""
    return """Dr. Michael Zhang
Professor at Saint Mary's University, Sobey School of Business
Research focus: Operations Management, Supply Chain, Revenue Management"""


def get_fallback_research_interests():
    """Fallback research interests"""
    return """Supply chain competition and coordination
Revenue and pricing management
Inventory management and optimization
Game theory in operations management
Dual-channel supply chains"""


def get_fallback_publications():
    """Fallback publications"""
    return [
        "Game theoretical perspectives on dual-channel supply chain competition with price discounts and pricing schemes",
        "Price fencing in the practice of revenue management: An overview and taxonomy",
        "Optimal fences and joint price and inventory decisions in distinct markets with demand leakage",
        "Coordinating a supply chain under the Stackelberg game with learning of distributional information"
    ]


# =============================================================================
# NODE 2: WRITE EMAIL WITH OPENAI
# =============================================================================

def write_email_with_ai_node(state: EmailAgentState) -> EmailAgentState:
    """
    Use OpenAI GPT to write a sophisticated, personalized email
    
    This is the magic! The AI reads the professor's research and creates
    a natural, intelligent email that sounds human-written.
    """
    print("\nNODE 2: Writing email with OpenAI GPT...")
    
    try:
        # Get OpenAI client
        client = get_openai_client()
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        
        # Extract information from state
        user_name = state.get("user_name", "Student")
        user_email = state.get("user_email", "")
        user_background = state.get("user_background", "")
        user_interests = state.get("user_research_interests", "")
        professor_info = state.get("professor_info", "")
        research_interests = state.get("research_interests", "")
        publications = state.get("publications", [])
        
        # Create a prompt for OpenAI
        prompt = f"""You are helping a student write a professional, thoughtful email to express interest in pursuing a PhD.

STUDENT INFORMATION:
Name: {user_name}
Background: {user_background}
Research Interests: {user_interests}

PROFESSOR INFORMATION:
{professor_info}

Professor's Research Interests:
{research_interests}

Notable Publications:
{chr(10).join([f"- {pub}" for pub in publications[:5]])}

TASK:
Write a professional, personalized email from {user_name} to Dr. Michael Zhang expressing interest in pursuing a PhD under his supervision. 

The email should:
1. Be warm and professional in tone
2. Show genuine understanding of Dr. Zhang's research
3. Connect the student's interests to specific aspects of the professor's work
4. Reference 1-2 specific publications or research areas
5. Be concise (about 250-300 words)
6. Include a clear call to action (requesting a meeting or conversation)

Write ONLY the email body. Do not include "Subject:" or any other headers.
Start with "Dear Dr. Zhang," and end with "Best regards," followed by the student's name.
"""

        print(f"Using OpenAI model: {model}")
        print("Generating personalized email...")
        
        # Call OpenAI API
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert at writing professional academic emails. You help students craft thoughtful, personalized emails to professors."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,  # Slightly creative but professional
            max_tokens=500
        )
        
        # Extract the generated email
        email_body = response.choices[0].message.content.strip()
        
        # Generate subject line with AI too
        subject_prompt = f"""Generate a professional email subject line for a PhD application inquiry email.
The student {user_name} is writing to Dr. Michael Zhang about pursuing a PhD in operations management.
Write ONLY the subject line, no quotes or extra text."""
        
        subject_response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You write professional email subject lines."},
                {"role": "user", "content": subject_prompt}
            ],
            temperature=0.5,
            max_tokens=50
        )
        
        email_subject = subject_response.choices[0].message.content.strip()
        
        # Update state
        state["email_subject"] = email_subject
        state["email_body"] = email_body
        state["messages"].append("AI-generated email created successfully")
        state["status"] = "email_drafted"
        
        print("Email generated successfully!")
        
    except Exception as e:
        print(f"Error using OpenAI: {e}")
        print("Falling back to template-based email...")
        
        # Fallback to template if OpenAI fails
        state["email_subject"] = f"PhD Application Inquiry - {state.get('user_name', 'Student')}"
        state["email_body"] = create_template_email(state)
        state["messages"].append(f"Used template email (OpenAI error: {str(e)})")
        state["status"] = "email_drafted_template"
    
    return state


def create_template_email(state):
    """Fallback template email if OpenAI fails"""
    user_name = state.get("user_name", "Student")
    user_background = state.get("user_background", "")
    
    return f"""Dear Dr. Zhang,

I hope this email finds you well. My name is {user_name}, and I am writing to express my strong interest in pursuing a PhD under your supervision at Saint Mary's University.

I have been following your research with great interest, particularly your work in supply chain management and revenue optimization. {user_background}

I am particularly drawn to your research on dual-channel supply chain competition and pricing strategies, as I believe this area has significant practical implications for modern business operations.

I would be honored to discuss potential research opportunities with you. I have attached my CV and would be happy to provide any additional materials you might need.

Thank you for considering my inquiry. I look forward to the possibility of working with you.

Best regards,
{user_name}"""


# =============================================================================
# NODE 3: HUMAN APPROVAL (HITL)
# =============================================================================

def human_approval_node(state: EmailAgentState) -> EmailAgentState:
    """
    Human-in-the-Loop approval - show email and get approval
    """
    print("\n" + "=" * 80)
    print("HUMAN APPROVAL REQUIRED")
    print("=" * 80)
    
    print("\nPROFESSOR RESEARCH SUMMARY:")
    print("-" * 80)
    print(state['professor_info'])
    
    if state.get('publications'):
        print("\nKEY PUBLICATIONS:")
        for i, pub in enumerate(state['publications'][:3], 1):
            print(f"   {i}. {pub}")
    
    print("\nEMAIL PREVIEW:")
    print("=" * 80)
    print(f"To: Dr. Michael Zhang <Michael.Zhang@smu.ca>")
    print(f"Subject: {state['email_subject']}\n")
    print(state['email_body'])
    print("=" * 80)
    
    print("\nIMPORTANT:")
    print(f"   This email will be sent to Michael.Zhang@smu.ca")
    
    # Get approval
    while True:
        approval = input("\nDo you approve this email? (yes/no): ").strip().lower()
        
        if approval in ['yes', 'y']:
            state["human_approved"] = True
            state["human_feedback"] = "Approved by user"
            state["messages"].append("Email approved by human")
            state["status"] = "approved"
            print("Email approved! Proceeding to send...")
            break
        elif approval in ['no', 'n']:
            state["human_approved"] = False
            feedback = input("What would you like to change? ")
            state["human_feedback"] = feedback
            state["messages"].append(f"Email rejected: {feedback}")
            state["status"] = "rejected"
            print("Email rejected. Workflow will stop.")
            break
        else:
            print("Please enter 'yes' or 'no'")
    
    return state


# =============================================================================
# NODE 4: SEND EMAIL
# =============================================================================

def send_email_node(state: EmailAgentState) -> EmailAgentState:
    """
    Send email via Gmail SMTP
    """
    print("\nNODE 4: Sending email...")
    
    if not state.get("human_approved", False):
        state["messages"].append("Email not sent - approval required")
        state["status"] = "cancelled"
        return state
    
    try:
        import smtplib
        import ssl
        from email.message import EmailMessage
        import platform
        
        # Get credentials from environment
        sender_email = os.getenv("GMAIL_ADDRESS")
        app_password = os.getenv("GMAIL_APP_PASSWORD")
        receiver_email = "Michael.Zhang@smu.ca"  # CHANGED: Now sends to Dr. Michael
        
        if not sender_email or not app_password:
            raise ValueError(
                "Email credentials not found! "
                "Please set GMAIL_ADDRESS and GMAIL_APP_PASSWORD in your .env file"
            )
        
        # Create email message
        msg = EmailMessage()
        msg['Subject'] = state['email_subject']
        msg['From'] = sender_email
        msg['To'] = receiver_email
        
        # Add project identifier to body
        email_content = state['email_body']
        email_content += f"\n\n{'='*60}\n"
        email_content += "NOTE: This email was generated using the LangGraph PhD Email Agent project\n"
        email_content += f"Project: {os.getenv('PROJECT_NAME', 'SMU_MBAN_2026')}\n"
        email_content += f"Generated using: OpenAI GPT + LangGraph\n"
        email_content += f"{'='*60}"
        
        msg.set_content(email_content)
        
        print(f"Sending from: {sender_email}")
        print(f"Sending to: {receiver_email}")
        
        # Send email with appropriate SSL context
        if platform.system() == 'Darwin':  # Mac
            context = ssl._create_unverified_context()
        else:  # Windows/Linux
            context = ssl.create_default_context()
        
        with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=context) as server:
            server.login(sender_email, app_password)
            server.send_message(msg)
        
        state["messages"].append(f"Email sent successfully to {receiver_email}")
        state["status"] = "sent"
        
        print(f"SUCCESS! Email sent to {receiver_email}")
        
        
    except Exception as e:
        state["messages"].append(f"Error sending email: {str(e)}")
        state["status"] = "error"
        print(f"\nERROR: {e}")
        print("\nTroubleshooting:")
        print("   1. Check your .env file has correct GMAIL_ADDRESS and GMAIL_APP_PASSWORD")
        print("   2. Verify you created a Gmail App Password (not regular password)")
        print("   3. Ensure 2-Step Verification is enabled on your Google account")
    
    return state


# =============================================================================
# NODE 5: REJECTION HANDLER
# =============================================================================

def rejection_node(state: EmailAgentState) -> EmailAgentState:
    """
    Handle email rejection
    """
    print("\nNODE 5: Email rejected by user")
    print(f"   Feedback: {state.get('human_feedback', 'No feedback provided')}")
    
    state["messages"].append("Workflow stopped - user rejected email")
    state["status"] = "workflow_stopped"
    
    print("\nIn a more advanced version, we could:")
    print("   - Use the feedback to regenerate the email with OpenAI")
    print("   - Loop back to the write_email node")
    print("   - Show the new version for approval again")
    
    return state


# =============================================================================
# CONDITIONAL EDGE
# =============================================================================

def should_send_email(state: EmailAgentState) -> str:
    """Decide whether to send or reject based on approval"""
    return "send" if state.get("human_approved", False) else "reject"


# =============================================================================
# WORKFLOW BUILDER
# =============================================================================

def create_email_workflow():
    """
    Build the LangGraph workflow with all nodes and edges
    """
    workflow = StateGraph(EmailAgentState)
    
    # Add nodes
    workflow.add_node("research", research_professor_node)
    workflow.add_node("write_email", write_email_with_ai_node)
    workflow.add_node("human_approval", human_approval_node)
    workflow.add_node("send_email", send_email_node)
    workflow.add_node("rejection", rejection_node)
    
    # Add edges
    workflow.add_edge(START, "research")
    workflow.add_edge("research", "write_email")
    workflow.add_edge("write_email", "human_approval")
    
    # Conditional edge: approve → send, reject → rejection
    workflow.add_conditional_edges(
        "human_approval",
        should_send_email,
        {"send": "send_email", "reject": "rejection"}
    )
    
    workflow.add_edge("send_email", END)
    workflow.add_edge("rejection", END)
    
    # Compile with memory
    memory = MemorySaver()
    app = workflow.compile(checkpointer=memory)
    
    return app


# =============================================================================
# MAIN FUNCTION
# =============================================================================

def main():
    """Main execution"""
    print("=" * 80)
    print("PhD EMAIL AGENT - OpenAI Enhanced Version")
    print("=" * 80)
    print("\nThis system uses OpenAI GPT to generate sophisticated emails!")
    print("\nWorkflow:")
    print("  1. Research Dr. Michael Zhang (Selenium web scraping)")
    print("  2. Generate personalized email (OpenAI GPT)")
    print("  3. Get your approval (Human-in-the-Loop)")
    print("  4. Send email (Gmail SMTP)")
    print("\n" + "=" * 80)
    
    # Check for required environment variables
    required_vars = ["OPENAI_API_KEY", "GMAIL_ADDRESS", "GMAIL_APP_PASSWORD"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print("\nERROR: Missing required environment variables:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\nPlease set these in your .env file")
        print("   See .env.example for template")
        return
    
    print("\nEnvironment variables loaded successfully")
    print(f"   - OpenAI Model: {os.getenv('OPENAI_MODEL', 'gpt-4o-mini')}")
    print(f"   - Gmail: {os.getenv('GMAIL_ADDRESS')}")
    print(f"   - Recipient: Michael.Zhang@smu.ca")
    
    # Get user input
    print("\n" + "=" * 80)
    print("Please provide your information:")
    print("=" * 80)
    
    user_name = input("\nYour name: ").strip() or "Student"
    
    user_email = input("Your email address: ").strip() or ""
    
    print("\nYour background (e.g., 'I have an MBA and 5 years of experience")
    print("   in supply chain management at a Fortune 500 company')")
    user_background = input("   → ").strip() or "I am interested in operations research."
    
    print("\nYour research interests (e.g., 'I'm interested in using machine")
    print("   learning for inventory optimization and demand forecasting')")
    user_interests = input("   → ").strip() or "Supply chain optimization and revenue management."
    
    # Create initial state
    initial_state = {
        "user_input": "Create PhD interest email",
        "user_name": user_name,
        "user_email": user_email,
        "user_background": user_background,
        "user_research_interests": user_interests,
        "professor_info": "",
        "research_interests": "",
        "publications": [],
        "email_subject": "",
        "email_body": "",
        "human_approved": False,
        "human_feedback": "",
        "status": "started",
        "messages": ["🚀 Workflow started"]
    }
    
    # Create and run workflow
    app = create_email_workflow()
    config = {"configurable": {"thread_id": "phd_email_openai"}}
    
    print("\n" + "=" * 80)
    print("EXECUTING WORKFLOW...")
    print("=" * 80)
    
    # Run workflow
    final_state = None
    for state in app.stream(initial_state, config):
        final_state = state
    
    # Print summary
    print("\n" + "=" * 80)
    print("WORKFLOW COMPLETE")
    print("=" * 80)
    
    if final_state:
        last_node = list(final_state.keys())[0]
        result = final_state[last_node]
        
        print(f"\nFinal Status: {result['status'].upper()}")
        print("\nExecution Log:")
        for msg in result['messages']:
            print(f"   {msg}")
        
        if result['status'] == 'sent':
            print("\nSUCCESS! Your AI-generated email has been sent!")
            print(f"Email sent to Michael.Zhang@smu.ca")
        elif result['status'] == 'workflow_stopped':
            print("\nWorkflow stopped - email was rejected.")
        elif result['status'] == 'error':
            print("\n An error occurred. Check the log above.")


if __name__ == "__main__":
    main()