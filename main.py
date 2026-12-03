from drafter import *
from dataclasses import dataclass
from bakery import assert_equal

set_website_title("Waste Calculator")
set_site_information(
    author="Zoe Tadele",
    description="Calculates waste for a input Area.",
    sources="Thanks to the Drafter docs and my study group.",
    planning=["plan.pdf", "design.pdf"],
    links=["https://github.com/ztadele/new-waste-calc-2026]
)
hide_debug_information()
set_website_framed(False)

@dataclass
class Waste:
    """Store information about one waste entry."""
    area: str
    waste_type: str
    waste_amount: float


@dataclass
class WasteCategory:
    """Store information about a waste category and its disposal method."""
    waste_category_name: str
    is_recyclable: bool
    disposable_method: str


@dataclass
class State:
    """Store the information used throughout the waste calculator."""
    area: str
    waste_list: list[Waste]
    waste_type: str
    waste_amount: float
    total_waste: float
    grade: str
    waste_categories: list[WasteCategory]


def create_initial_state():
    """Create the initial state with empty waste information."""
    return State("", [], "", 0.0, 0.0, "", [
        WasteCategory("Plastic", True, "Place in the recycling bin."),
        WasteCategory("Paper", True, "Place in the recycling bin."),
        WasteCategory("Glass", True, "Place in the recycling bin."),
        WasteCategory("Metal", True, "Place in the recycling bin."),
        WasteCategory("Other", False, "Dispose of according to local guidelines.")
    ])


def can_recycle(waste_type: str) -> bool:
    """Check whether a waste type is recyclable.

    Args:
        waste_type: The name of the waste category.

    Returns:
        True if the waste can be recycled, otherwise False.
    """
    waste_type = waste_type.lower()
    if waste_type == "plastic":
        return True
    elif waste_type == "glass":
        return True
    elif waste_type == "metal":
        return True
    elif waste_type == "paper":
        return True
    else:
        return False


def waste_present(waste_amount: float) -> str:
    """Describe the amount of waste recorded.

    Args:
        waste_amount: The total amount of waste in pounds.

    Returns:
        A message describing the waste amount.
    """
    if waste_amount == 0:
        return "No waste found, try again!"
    elif waste_amount > 50:
        return "high waste amount (greater than 50 lbs)"
    else:
        return "low waste count (50 lbs or less)"


def save_waste_entry(state: State) -> State:
    """Add a new waste entry and update the total waste.

    Args:
        state: The current calculator state.

    Returns:
        The updated calculator state.
    """
    new_waste = Waste(
        state.area,
        state.waste_type,
        state.waste_amount
    )
    state.waste_list.append(new_waste)
    state.total_waste = 0.0
    for item in state.waste_list:
        state.total_waste += item.waste_amount
    return state


@route
def index(state: State) -> Page:
    """Display the welcome page and link to the input page."""
    return Page(state, [
        Header("Welcome to the Waste Calculator!"),
        Text("Hi! This is the home page for our waste calculator website."),
        Text("Enter your waste information."),
        Button("Go to Inputs Page", "add_waste")
    ])


@route
def add_waste(state: State) -> Page:
    """Display the input boxes for the user's area and waste amount."""
    return Page(state, [
        Header("Add Waste Page"),
        Text("Enter your waste information:"),
        Text("Enter Area (e.g., Kitchen, Office, Dorm):"),
        TextBox("area", state.area),
        Text("Enter Waste Amount (lbs, decimals like 2.5 are allowed):"),
        TextBox("waste_amount", state.waste_amount),
        Button("Submit Waste", "waste_categories"),
        Button("Back to Start", "index")
    ])


@route
def waste_categories(state: State, area: str, waste_amount: str) -> Page:
    """Save the user's information and display available waste categories.

    Args:
        area: The area where the waste was produced.
        waste_amount: The amount of waste in pounds.
    """
    try:
        float(area.strip())
        area_is_number = True
    except ValueError:
        area_is_number = False

    if area.strip() == "" or area_is_number:
        return Page(state, [
            Header("Invalid Waste Information"),
            Text("Please enter a valid area name (words like 'Kitchen' or 'Office', not a number)."),
            Button("Back to Add Waste", "add_waste")
        ])

    try:
        amount = float(waste_amount)
    except ValueError:
        return Page(state, [
            Header("Invalid Waste Information"),
            Text("Please enter a valid number for the waste amount (e.g., 5 or 2.5)."),
            Button("Back to Add Waste", "add_waste")
        ])

    if amount <= 0:
        return Page(state, [
            Header("Invalid Waste Information"),
            Text("Please enter a waste amount greater than zero."),
            Button("Back to Add Waste", "add_waste")
        ])

    state.area = area
    state.waste_amount = amount

    category_text = []
    for category in state.waste_categories:
        category_text.append(
            Text(category.waste_category_name + ": " + category.disposable_method)
        )

    return Page(state, [
        Header("Waste Categories Page"),
        Text("Please select your waste type:"),
        *category_text,
        SelectBox("waste_type", ["Plastic", "Paper", "Glass", "Metal", "Other"]),
        Button("Submit Waste", "view_waste"),
        Button("Back to Add Waste", "add_waste")
    ])


@route
def view_waste(state: State, waste_type: str) -> Page:
    """Save the selected waste type and display the total waste amount.

    Args:
        waste_type: The waste category selected by the user.
    """
    state.waste_type = waste_type
    state = save_waste_entry(state)

    # Reset area and amount so the user can add another entry if needed
    state.area = ""
    state.waste_amount = 0.0

    entries_text = []
    for item in state.waste_list:
        entries_text.append(
            Text(item.area + " - " + item.waste_type + ": " + str(item.waste_amount) + " lbs")
        )

    return Page(state, [
        Header("Your Total Waste"),
        Text("Here is your waste calculation:"),
        *entries_text,
        Text(str(state.total_waste)),
        Text("Amount of total waste recorded (in pounds)."),
        Button("Add More Waste", "add_waste"),
        Button("View Waste Grade", "return_grade")
    ])


@route
def return_grade(state: State) -> Page:
    """Calculate and save a letter grade based on total waste."""
    if state.total_waste <= 10:
        state.grade = "A"
    elif state.total_waste <= 25:
        state.grade = "B"
    elif state.total_waste <= 50:
        state.grade = "C"
    else:
        state.grade = "D"

    return Page(state, [
        Header("Waste Grade Calculation"),
        Text("Your waste grade has been calculated!"),
        Text("Your grade: " + state.grade),
        Button("Continue to Grade", "view_grade")
    ])


@route
def view_grade(state: State) -> Page:
    """Display the user's waste grade and feedback."""
    if state.grade == "A":
        feedback = "Excellent! You have a low amount of waste."
    elif state.grade == "B":
        feedback = "Good job! Your waste amount is pretty low."
    elif state.grade == "C":
        feedback = "Your waste amount is moderate. Consider recycling more or take a look at the advice on the next page."
    else:
        feedback = "Your waste amount is high. Try reducing and recycling waste and take a look at the advice on the next page."

    return Page(state, [
        Header("Your Waste Grade"),
        Text("Your final waste grade is:"),
        Text(state.grade),
        Text(feedback),
        Button("View Waste Advice", "view_advice")
    ])


@route
def view_advice(state: State) -> Page:
    """Display waste reduction advice based on the user's grade."""
    if state.grade == "A":
        advice = "Keep up the great work! Continue recycling and reducing waste."
    elif state.grade == "B":
        advice = "Try reusing containers and recycling paper, plastic, and metal."
    elif state.grade == "C":
        advice = "Consider composting food scraps and reducing single-use plastics."
    else:
        advice = "Start separating recyclable materials and look for ways to reuse items online."

    areas_text = []
    for item in state.waste_list:
        areas_text.append(
            Text("Area: " + item.area + " (" + str(item.waste_amount) + " lbs of " + item.waste_type + ")")
        )

    return Page(state, [
        Header("Waste Reduction Advice"),
        Text("Here is your personalized waste advice:"),
        Text(advice),
        *areas_text,
        Text("Recyclable: " + str(can_recycle(state.waste_type))),
        Text(waste_present(state.total_waste)),
        Button("Restart Calculator", "restart_calc")
    ])


@route
def restart_calc(state: State) -> Page:
    """Reset the user's waste information and display a confirmation page."""
    state.area = ""
    state.waste_list = []
    state.waste_type = ""
    state.waste_amount = 0.0
    state.total_waste = 0.0
    state.grade = ""

    return Page(state, [
        Header("Calculator Restarted"),
        Text("Your calculator has been reset!"),
        Text("You can now enter new waste information."),
        Button("Return to Start", "index")
    ])


start_server(create_initial_state())

