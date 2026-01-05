
from typing import List
from pydantic import BaseModel
from pydantic.json_schema import SkipJsonSchema
from typing import Literal
from openai import OpenAI

# Initialize OpenAI client (assume API key is set in environment)
client = OpenAI()

# Data Models
class TaskPayload(BaseModel):
    title: str
    description: str

class Task(TaskPayload):
    id: str
    status: Literal["pending", "in_progress", "completed"] = "pending"

class Issue(BaseModel):
    id: str
    title: str
    description: str

class TeamMember(BaseModel):
    id: str
    name: str
    role: str
    expertise: str  # Brief description of skills and areas of interest

class TaskAssignment(BaseModel):
    task_id: str
    team_member_id: str

# Data Access Layer (stubbed - assume these return real data)
class DataAccess:
    def get_issue(self, issue_id: str) -> Issue:
        """Fetch issue details from database"""
        pass

    def get_issues(self, issue_ids: List[str]) -> List[Issue]:
        """Fetch issue details from database"""
        pass

    def get_tasks(self,
        issue_id: str = None,
        issue_ids: List[str] = None,
        task_ids: List[str] = None,
        assigned_team_member: str = None,
        status: Literal["pending", "in_progress", "completed"] = None
    ) -> List[Task]:
        """Fetch tasks based on filters"""
        pass

    def get_team_members(self) -> List[TeamMember]:
        """Fetch all team members"""
        pass

    def get_team_member(self, team_member_id: str) -> TeamMember:
        """Fetch a specific team member by ID"""
        pass

dao = DataAccess()

# EXAMPLE: Partially implemented - shows structured output pattern
def extract_tasks_from_issue(issue_id: str) -> List[TaskPayload]:
    """Extract actionable tasks from an issue description using AI"""
    issue = dao.get_issue(issue_id)

    class TaskList(BaseModel):
        tasks: List[TaskPayload]

    completion = client.beta.chat.completions.parse(
        model="gpt-4o-2024-08-06",
        messages=[
            {"role": "system", "content": """
TODO: You are assistant that extracts tasks from a project issue description..Identify the concrete work items that can be assigned to a team member. For each task. 
             Provide a short title and a brief description. Exclude ideas, discussions
"""},
            {"role": "user", "content": issue.description}
        ],
        response_format=TaskList
    )

    # Extract the parsed response from the completion
    result = completion.choices[0].message.parsed
    return result.tasks

# TODO: Implement this function
def assign_tasks_to_team(issue_id: str, tasks: List[Task]) -> List[TaskAssignment]:
    """Assign each task to the most relevant team member based on their expertise"""
    team_members = dao.get_team_members()

    class AssignmentList(BaseModel):
        assignments: List[TaskAssignment]

    completion = client.beta.chat.completions.parse(
        model='gpt-4o-2024-08-06',
        messages=[
            {'role':'system',
             'content':'You are an assistant that assignes tasks to team members'
             'For each tasks, select the most appropriate team member based on their  role and expertise'
             'Assign exactly one team mmembet per task'
             'Only use the team members provided'}
        ]
    )    

# TODO: Implement this function
def generate_reminder_message(team_member_id: str) -> str:
    """Generate a friendly reminder message for a team member about their assigned tasks"""

    # Fetch team member details
    team_member = dao.get_team_member(team_member_id)

    # Fetch this team member's pending tasks
    tasks = dao.get_tasks(
        assigned_team_member=team_member_id,
        status="pending"
    )

    # Generate a friendly reminder using AI
    completion = client.chat.completions.create(
        model="gpt-4o-2024-08-06",
        messages=[
            {
                "role": "system",
                "content": (
                    "You write friendly, professional reminder messages for teammates. "
                    "The tone should be polite, supportive, and concise."
                )
            },
            {
                "role": "user",
                "content": (
                    f"Team member name: {team_member.name}\n"
                    f"Role: {team_member.role}\n"
                    f"Pending tasks: {tasks}\n\n"
                    "Write a short reminder message."
                )
            }
        ]
    )

    return completion.choices[0].message.content
