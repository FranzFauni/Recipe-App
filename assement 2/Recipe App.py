"""
? For this project I was tasked to create an app that will include 1 out of 5 API that was given to the -
? class, which I have chosen the meal database api.

? With the api implementation it should also be done and presented with a GUI using tkinter.

? Concept of my app is to essentially be a random recipe suggester with a button to refresh if you dont like the recipe given.

!note: my comment lines have special figures such as "?" and "!". I am using a plugin called better comments 
!so I can color code my comments and make the blocks of code much easier to find
"""

import tkinter as tk #!to import tkinter to python
from tkinter import *
from tkinter import ttk #!used for Combobox (dropdown)
import requests #!used to make HTTP requests to the API
from PIL import Image, ImageTk #!used to load and display images
from io import BytesIO #!used to hold image data in memory

"""
!-*-*-*-*-*-*-*-*-*-*-*-*-*-*-
! FUNCTION: get_random_meal
! Purpose:
! - Fetches a random recipe from TheMealDB API
!-*-*-*-*-*-*-*-*-*-*-*-*-*-*-
"""
def get_random_meal():
    url = "https://www.themealdb.com/api/json/v1/1/random.php"
    response = requests.get(url)
    data = response.json()
    return data["meals"][0]


"""
!-*-*-*-*-*-*-*-*-*-*-*-*-*-*-
! FUNCTION: get_meal_by_id
! Purpose:
! - Fetches a specific recipe using its ID
!-*-*-*-*-*-*-*-*-*-*-*-*-*-*-
"""
def get_meal_by_id(meal_id):
    url = f"https://www.themealdb.com/api/json/v1/1/lookup.php?i={meal_id}"
    response = requests.get(url)
    data = response.json()
    return data["meals"][0]


"""
!-*-*-*-*-*-*-*-*-*-*-*-*-*-*-
! FUNCTION: get_meal_list
! Purpose:
! - Loads meal names into the dropdown menu
! - Stores meal name → ID mapping
!-*-*-*-*-*-*-*-*-*-*-*-*-*-*-
"""
def get_meal_list():
    url = "https://www.themealdb.com/api/json/v1/1/search.php?f=a"
    response = requests.get(url)
    data = response.json()
    meals = data["meals"]

    meal_names = []
    meal_id_map.clear()

    for meal in meals:
        meal_names.append(meal["strMeal"])
        meal_id_map[meal["strMeal"]] = meal["idMeal"]

    meal_dropdown["values"] = meal_names #? set dropdown values
    meal_dropdown.current(0) #? set default selection


"""
!-*-*-*-*-*-*-*-*-*-*-*-*-*-*-
#! FUNCTION: show_meal
#! Purpose:
#! - Updates GUI with recipe details
#! - Used by both random and dropdown selection
!-*-*-*-*-*-*-*-*-*-*-*-*-*-*-
"""
def show_meal(meal=None):

    #? if no meal is passed, fetch another random recipe
    if meal is None:
        meal = get_random_meal()

    #? update title and info
    meal_name_var.set(meal["strMeal"])
    info_var.set(meal["strCategory"] + " | " + meal["strArea"])

    #? build ingredients text
    ingredients_text = "Ingredients:\n\n"

    for i in range(1, 21):
        ing = meal.get(f"strIngredient{i}")
        mea = meal.get(f"strMeasure{i}")

        if ing and ing.strip():
            ingredients_text += f"- {ing} ({mea})\n"

    ingredients_text += "\nInstructions:\n\n" + meal["strInstructions"]

    text_box.delete("1.0", tk.END)
    text_box.insert(tk.END, ingredients_text)

    """
    !-*-*-*-*-*-*-*-*-*-*-*-*-*-*-
    ! IMAGE HANDLING
    !-*-*-*-*-*-*-*-*-*-*-*-*-*-*-
    """
    img_url = meal["strMealThumb"]
    img_data = requests.get(img_url).content

    img = Image.open(BytesIO(img_data))
    img = img.resize((200, 200))
    tk_img = ImageTk.PhotoImage(img)

    picture_label.config(image=tk_img)
    picture_label.image = tk_img


"""
!-*-*-*-*-*-*-*-*-*-*-*-*-*-*-
! FUNCTION: on_dropdown_select
! Purpose:
! - Triggered when user selects a meal from dropdown
!-*-*-*-*-*-*-*-*-*-*-*-*-*-*-
"""
def on_dropdown_select(event):
    meal_name = selected_meal.get()
    meal_id = meal_id_map[meal_name]
    meal = get_meal_by_id(meal_id)
    show_meal(meal)


#! ---------------------------
#! MAIN GUI WINDOW
#! ---------------------------
root = tk.Tk()
root.title("Random Recipe App")
root.geometry("800x900")
root.configure(bg="#F1FAEE")


#? tkinter variables
meal_name_var = StringVar()
info_var = StringVar()
selected_meal = StringVar()
meal_id_map = {}

#? app title
title = Label(root, text="Recipe Of The Day!", font=("Cambria", 20), bg="#F1FAEE")
title.pack(pady=10)

#? dropdown label
dropdown_label = Label(root, text="Choose a Recipe", font=("Cambria", 14), bg="#F1FAEE")
dropdown_label.pack(pady=5)

#? dropdown menu
meal_dropdown = ttk.Combobox(root, textvariable=selected_meal, font=("Cambria", 12), state="readonly", width=40)
meal_dropdown.pack(pady=5)
meal_dropdown.bind("<<ComboboxSelected>>", on_dropdown_select)

#? meal name
meal_name_label = Label(root, textvariable=meal_name_var, font=("Cambria", 18), bg="#F1FAEE")
meal_name_label.pack(pady=5)

#? category and origin
info_label = Label(root, textvariable=info_var, font=("Cambria", 14), bg="#F1FAEE")
info_label.pack(pady=5)

#? meal image
picture_label = Label(root, bg="#F1FAEE")
picture_label.pack(pady=10)

#? ingredients and instructions box
text_box = Text(root, width=60, height=15, wrap="word", padx=10, font=("Cambria", 12), bg="#A8DADC")
text_box.pack(pady=10)

#? random recipe button
button = Button(root, text="Get A New Recipe", font=("Cambria", 14), bg="#E63946", fg="white", padx=15, pady=10, command=lambda: show_meal())
button.pack(pady=20)

#? load data on startup
get_meal_list()
show_meal()

root.mainloop()
