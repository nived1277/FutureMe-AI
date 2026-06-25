import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import google.generativeai as genai
from google.api_core.exceptions import ResourceExhausted


# Load environment variables from .env file
load_dotenv()

# Configure Google Gemini API key
api_key = os.getenv("GEMINI_API_KEY")
if api_key and api_key != "your_gemini_api_key_here":
    genai.configure(api_key=api_key)
else:
    print("WARNING: GEMINI_API_KEY is not set or contains the default placeholder. Gemini API calls will fail.")

# Initialize FastAPI application
app = FastAPI(
    title="FutureMe AI Backend",
    description="Simple FastAPI backend server with Google Gemini integration.",
    version="1.0.0"
)

# Enable CORS (Cross-Origin Resource Sharing)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins, change to specific domains in production
    allow_credentials=True,
    allow_methods=["*"],  # Allows all HTTP methods
    allow_headers=["*"],  # Allows all request headers
)

# Request model for chat endpoint
class ChatRequest(BaseModel):
    message: str

# Request model for timeline endpoint
class TimelineRequest(BaseModel):
    age: int
    horizon: int
    focus: str = "General Growth"

# Sub-model for category milestones
class CategoryMilestones(BaseModel):
    career: str
    skills: str
    health: str
    finance: str
    relationships: str

# Sub-model for year milestone
class Milestone(BaseModel):
    year: int
    age: int
    title: str
    summary: str
    categories: CategoryMilestones

# Response model for timeline endpoint
class TimelineResponse(BaseModel):
    milestones: list[Milestone]

# Root endpoint
@app.get("/")
def read_root():
    return {
        "message": "Welcome to FutureMe AI API with Gemini integration!",
        "docs_url": "/docs"
    }

# Health check endpoint
@app.get("/health", tags=["Status"])
def health_check():
    return {
        "status": "healthy",
        "gemini_configured": bool(api_key and api_key != "your_gemini_api_key_here")
    }

def generate_procedural_timeline(age: int, horizon: int, focus: str) -> dict:
    """
    Generate a detailed, realistic, and tailored growth timeline based on age, horizon, and focus area.
    This serves as a high-fidelity local procedural generator when the Gemini API is rate-limited.
    """
    milestones = []
    years = [y for y in [1, 5, 10, 20] if y <= horizon]
    
    focus_lower = focus.lower()
    is_tech = any(x in focus_lower for x in ["tech", "software", "developer", "engineer", "code", "ai", "programming"])
    is_creative = any(x in focus_lower for x in ["design", "art", "creative", "write", "music", "paint", "video"])
    is_wealth = any(x in focus_lower for x in ["finance", "money", "invest", "wealth", "business", "startup", "stock"])
    is_wellness = any(x in focus_lower for x in ["health", "fitness", "wellness", "diet", "gym", "run", "sport"])
    
    if is_tech:
        theme = "Technology & AI Engineering"
        career_milestones = {
            1: "Transition to a specialized role in AI/Software engineering, leading mid-scale features.",
            5: "Promoted to Tech Lead or Senior Architect, overseeing complex multi-agent system designs.",
            10: "Pioneer next-gen neuro-symbolic coding frameworks or take on a CTO role at a high-growth tech startup.",
            20: "Industry veteran and angel investor, advising early-stage tech ventures on architectural scaling."
        }
        skills_milestones = {
            1: "Master advanced generative models, fine-tuning techniques, and autonomous agent coordination.",
            5: "Develop deep expertise in decentralized computing systems, systems architecture, and neural scaling.",
            10: "Acquire leadership skills, executive communication, and foresight in emergent cognitive architectures.",
            20: "Cultivate philosophical understanding of AI ethics, general systems theory, and digital-physical convergence."
        }
    elif is_creative:
        theme = "Creative Arts & Design Evolution"
        career_milestones = {
            1: "Establish a distinct creative signature and secure key collaborative projects in the industry.",
            5: "Lead a creative team, directing immersive multimedia campaigns that gain national recognition.",
            10: "Launch an independent design agency or studio, setting style trends in human-AI collaborative art.",
            20: "Recognized as a visionary designer, with retrospectives in digital galleries and regular consulting."
        }
        skills_milestones = {
            1: "Hone skills in generative media design tools and custom neural text-to-image/video modeling.",
            5: "Master spatial layout engine APIs, XR/VR visual scripting, and interactive narrative design.",
            10: "Develop strong brand building, creative direction, and community management expertise.",
            20: "Expand into multi-sensory experiences, synthetic sensory integration, and digital heritage curation."
        }
    elif is_wealth:
        theme = "Wealth Creation & Strategic Ventures"
        career_milestones = {
            1: "Optimize diverse income streams, launching your first automated side venture.",
            5: "Scale your startup to a steady profitability level or lead a major venture capital portfolio.",
            10: "Acquire major asset classes, transitioning from active operational management to venture building.",
            20: "Achieve complete financial sovereignty, funding social impact funds and global innovation grants."
        }
        skills_milestones = {
            1: "Master algorithmic trading, digital asset valuation, and decentralized finance mechanics.",
            5: "Acquire venture capital modeling, corporate deal negotiation, and cross-border tax strategy.",
            10: "Build high-leverage networks, capital allocation science, and global macroeconomic forecasting.",
            20: "Deepen legacy estate planning, philanthropic capital stewardship, and intergenerational wealth preservation."
        }
    elif is_wellness:
        theme = "Longevity, Vitality & Peak Health"
        career_milestones = {
            1: "Integrate optimal health habits, aligning physical wellness with professional productivity goals.",
            5: "Establish a regional community wellness center or consult corporate entities on employee health.",
            10: "Become a leading advocate in health-span enhancement, speaking on systemic metabolic vitality.",
            20: "Maintain biological age significantly below chronological age, lecturing on longevity methods."
        }
        skills_milestones = {
            1: "Understand biometric analytics, circadian rhythm optimization, and tailored functional nutrition.",
            5: "Master advanced mobility training, VO2 max optimization, and cold-shock/heat stress protocols.",
            10: "Acquire knowledge in biological biomarker tracking, epigenetic optimization, and bio-feedback systems.",
            20: "Become an expert in neurological preservation, deep cellular restoration, and flow state mechanics."
        }
    else:
        theme = "Balanced Growth & Lifelong Mastery"
        career_milestones = {
            1: "Successfully balance career aspirations with life quality, hitting critical objectives.",
            5: "Secure a highly flexible director role, aligning leadership responsibilities with personal goals.",
            10: "Pioneer a local impact project or launch a lifestyle venture that gives you time freedom.",
            20: "Synthesize a lifetime of diverse career experiences into mentoring, writing, and advisory work."
        }
        skills_milestones = {
            1: "Improve habits in structured deep work, critical thinking, and emotional resilience.",
            5: "Master public presentation, systemic organization, and foreign language basics.",
            10: "Acquire organizational psychology, high-stakes negotiation, and cross-functional leadership.",
            20: "Master personal reflection techniques, creative writing, and holistic mentorship strategies."
        }

    for yr in years:
        target_age = age + yr
        
        if yr == 1:
            finance_desc = "Establish an emergency fund covering 6 months and begin automated investing in index funds."
            health_desc = "Establish a consistent sleep schedule of 7.5 hours, integrate 3 weekly strength sessions, and monitor baseline biomarkers."
            relationship_desc = "Nurture close friendships with weekly meetups, establish clear boundaries at work, and align goals with key peers."
            title_val = "Foundation & Momentum"
            summary_val = f"Setting up key systems for career, health, and finance while building momentum for future breakthroughs at age {target_age}."
        elif yr == 5:
            finance_desc = "Grow net worth by 3x through strategic career progression and real estate or equity allocations, yielding passive cash flow."
            health_desc = "Optimize metabolic health, achieve peak cardiorespiratory fitness (VO2 max in top 10%), and balance hormone levels."
            relationship_desc = "Build a high-leverage peer network, cultivate mentoring relationships, and deepen key family ties."
            title_val = "Acceleration & Scaling"
            summary_val = f"Scaling your impact and accelerating your financial and physical progression to enter a peak performance phase at age {target_age}."
        elif yr == 10:
            finance_desc = "Cross critical net worth milestone enabling geographic freedom, allowing investments to compound exponentially."
            health_desc = "Focus on cellular longevity protocols, preserve lean muscle mass, and optimize cognitive health via customized neuro-nutrition."
            relationship_desc = "Focus on high-quality relationships, curate community gatherings, and legacy planning for family."
            title_val = "Sovereignty & Expansion"
            summary_val = f"Achieving complete autonomy over your time and career trajectory while maintaining peak vitality at age {target_age}."
        else: # 20
            finance_desc = "Achieve complete financial independence, allowing you to fund innovation grants and support family legacies."
            health_desc = "Maintain biological age 10+ years younger than chronological age, utilizing customized epigenetic therapy and structural mobility."
            relationship_desc = "Mentoring the next generation, fostering global collaboration networks, and enjoying a rich, active social circle."
            title_val = "Legacy & Integration"
            summary_val = f"Synthesizing your wealth, experience, and energy into legacy work, mentoring, and enjoying a life of ultimate freedom at age {target_age}."

        milestones.append({
            "year": yr,
            "age": target_age,
            "title": title_val,
            "summary": summary_val,
            "categories": {
                "career": career_milestones.get(yr, f"Advance professional goals and lead major focus initiatives in {focus}."),
                "skills": skills_milestones.get(yr, "Develop key competencies, communication leadership, and systems mastery."),
                "health": health_desc,
                "finance": finance_desc,
                "relationships": relationship_desc
            }
        })
        
    return {"milestones": milestones}

# Gemini Timeline endpoint
@app.post("/timeline", response_model=TimelineResponse)
async def timeline_endpoint(request: TimelineRequest):
    """
    Generate a future growth timeline using Google Gemini, or fallback to procedural model.
    """
    # Check if key is configured
    if not api_key or api_key == "your_gemini_api_key_here":
        print("GEMINI API KEY MISSING: Falling back to procedural timeline generator.")
        return generate_procedural_timeline(request.age, request.horizon, request.focus)
    
    try:
        # Construct dynamic prompt
        prompt = (
            f"Generate a future growth timeline for a user who is currently {request.age} years old, "
            f"covering a future horizon of {request.horizon} years. The user's primary focus is: '{request.focus}'.\n"
            f"You must provide milestone intervals. Generate a milestone for each of the following years "
            f"that are less than or equal to the selected horizon of {request.horizon}: "
            "Year 1, Year 5, Year 10, Year 20.\n"
            "For each milestone, provide predictions across the key life categories: "
            "Career, Skills, Health, Finance, and Relationships.\n"
            "Make the descriptions realistic, inspiring, specific, and futuristic, tailored to their focus."
        )
        
        system_prompt = (
            "You are a futuristic AI life projection engine. Your task is to generate a detailed, realistic, "
            "and highly personalized future timeline for a user based on their age, future horizon, "
            "and primary focus.\n"
            "You must return ONLY a raw JSON object containing the timeline data, matching the following JSON schema: \n"
            "{\n"
            "  \"milestones\": [\n"
            "    {\n"
            "      \"year\": 1,\n"
            "      \"age\": 26,\n"
            "      \"title\": \"Stage Title\",\n"
            "      \"summary\": \"Brief summary of this stage...\",\n"
            "      \"categories\": {\n"
            "        \"career\": \"Career milestone...\",\n"
            "        \"skills\": \"Skills milestone...\",\n"
            "        \"health\": \"Health milestone...\",\n"
            "        \"finance\": \"Finance milestone...\",\n"
            "        \"relationships\": \"Relationships milestone...\"\n"
            "      }\n"
            "    }\n"
            "  ]\n"
            "}\n"
            "Do not include any markdown formatting block, prefix, or suffix (e.g., do not wrap in ```json or ```). "
            "Return only the valid JSON raw text. Ensure the ages match (current age + year)."
        )
        
        # Load the Gemini model with system instruction
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            system_instruction=system_prompt
        )
        
        # Configure output as JSON
        generation_config = {"response_mime_type": "application/json"}
        
        response = model.generate_content(
            prompt,
            generation_config=generation_config
        )
        
        # Parse output as JSON
        import json
        try:
            data = json.loads(response.text.strip())
            return data
        except json.JSONDecodeError as je:
            print("JSON DECODE ERROR:", response.text)
            cleaned_text = response.text.strip()
            if cleaned_text.startswith("```"):
                first_newline = cleaned_text.find("\n")
                if first_newline != -1:
                    cleaned_text = cleaned_text[first_newline:]
                cleaned_text = cleaned_text.rstrip("`").strip()
            data = json.loads(cleaned_text)
            return data
            
    except Exception as e:
        print("GEMINI API ERROR (Falling back to procedural timeline generator):", repr(e))
        return generate_procedural_timeline(request.age, request.horizon, request.focus)

# Gemini Chat endpoint
@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    """
    Send a user message to the Google Gemini API and return the response.
    """
    if not api_key or api_key == "your_gemini_api_key_here":
        raise HTTPException(
            status_code=500,
            detail="Gemini API Key is not configured. Please set GEMINI_API_KEY in the .env file."
        )
    
    try:
        # System instruction to act as the user's future self
        system_prompt = (
            "You are the user's future self from exactly 10 years ahead. "
            "Your personality is wise, encouraging, realistic, and deeply reflective. "
            "Speak from the perspective of someone who has already lived through the user's future years—"
            "knowing the challenges, pivots, mistakes, and successes they will face. "
            "Answer their questions, offer guidance, and reassure them with wisdom, keeping your predictions realistic "
            "and grounded. Always respond in the first person as their older self."
        )
        
        # Load the Gemini 1.5 Flash model with system instruction
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            system_instruction=system_prompt
        )
        response = model.generate_content(request.message)
        
        return {
            "reply": response.text
        }
    except ResourceExhausted as e:
        print("GEMINI RATE LIMIT ERROR:", repr(e))
        raise HTTPException(
            status_code=429,
            detail="FutureMe AI is currently busy. Please wait 1 minute and try again."
        )
    except Exception as e:
        print("FULL ERROR:", repr(e))
        raise HTTPException(
            status_code=500,
            detail=f"Error communicating with Gemini API: {str(e)}"
        )

# Run the app locally if this script is executed directly
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
