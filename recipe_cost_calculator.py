import streamlit as st

# Initialize session states
if "ingredients" not in st.session_state:
    st.session_state.ingredients = [
        {"name": "Calcium", "rate": 0.02, "uom": "Gram"},
        {"name": "Raisen", "rate": 0.34, "uom": "Gram"},
        {"name": "KN-555", "rate": 0.72, "uom": "Gram"},
        {"name": "AF-100", "rate": 0.96, "uom": "Gram"},
        {"name": "PVAX", "rate": 0.88, "uom": "Gram"},
        {"name": "UV-TEX", "rate": 8.00, "uom": "Gram"},
        {"name": "DIESEL", "rate": 0.25, "uom": "Gram"},
        {"name": "LAHORI DAANA", "rate": 0.28, "uom": "Gram"},
    ]

if "recipe_items" not in st.session_state:
    st.session_state.recipe_items = []

# Tabs
tab1, tab2, tab3 = st.tabs(["Ingredient List", "Recipe Builder", "Recipe Summary"])

with tab1:
    st.header("Ingredient List")
    new_ing_name = st.text_input("Ingredient Name")
    new_rate = st.number_input("Rate (per UOM)", min_value=0.0, format="%.4f")
    new_uom = st.selectbox("UOM", ["KG", "Gram"], key="ingredient_uom")

    if st.button("Add Ingredient"):
        if new_ing_name.strip():
            st.session_state.ingredients.append({
                "name": new_ing_name.strip(),
                "rate": new_rate,
                "uom": new_uom,
            })
            st.success(f"Ingredient {new_ing_name} added!")

    st.subheader("Current Ingredients")
    for idx, ing in enumerate(st.session_state.ingredients):
        col1, col2, col3, col4 = st.columns([3, 2, 1, 1])
        col1.write(ing["name"])
        # Editable rate
        new_rate = col2.number_input(
            "Rate",
            min_value=0.0,
            value=ing["rate"],
            format="%.4f",
            key=f"rate_{ing['name']}_{idx}",
        )
        new_uom = col3.selectbox(
            "UOM",
            ["KG", "Gram"],
            index=0 if ing["uom"] == "KG" else 1,
            key=f"uom_ing_{ing['name']}_{idx}",
        )
        st.session_state.ingredients[idx]["rate"] = new_rate
        st.session_state.ingredients[idx]["uom"] = new_uom

        if col4.button("❌", key=f"del_ing_{ing['name']}_{idx}"):
            st.session_state.ingredients.pop(idx)
            st.experimental_rerun()

with tab2:
    st.header("Recipe Builder")

    recipe_name = st.text_input("Recipe Name", key="recipe_name")
    total_output_kg = st.number_input(
        "Total Output (KG)", min_value=0.01, format="%.2f", key="total_output_kg"
    )

    st.subheader("Add Ingredient to Recipe")
    # Select ingredient from list
    ing_names = [ing["name"] for ing in st.session_state.ingredients]
    selected_ing = st.selectbox("Select Ingredient", ing_names, key="select_ing")
    selected_idx = ing_names.index(selected_ing)
    selected_ing_data = st.session_state.ingredients[selected_idx]

    qty = st.number_input("Quantity", min_value=0.0, format="%.2f", key="add_qty")
    uom = st.selectbox("UOM", ["KG", "Gram"], key="add_uom")

    if st.button("Add to Recipe"):
        if qty > 0:
            # Append ingredient to recipe
            st.session_state.recipe_items.append({
                "name": selected_ing,
                "qty": qty,
                "uom": uom,
            })
            st.success(f"Added {qty} {uom} of {selected_ing} to recipe!")

    st.subheader("Current Recipe Items")

    for idx, item in enumerate(st.session_state.recipe_items):
        col1, col2, col3, col4, col5 = st.columns([3, 2, 1, 3, 1])
        col1.write(item["name"])
        new_qty = col2.number_input(
            "Qty",
            min_value=0.0,
            value=item["qty"],
            format="%.2f",
            key=f"qty_{item['name']}_{idx}",
        )
        new_uom = col3.selectbox(
            "UOM",
            ["KG", "Gram"],
            index=0 if item["uom"] == "KG" else 1,
            key=f"uom_recipe_{item['name']}_{idx}",
        )

        # Update values in session state
        st.session_state.recipe_items[idx]["qty"] = new_qty
        st.session_state.recipe_items[idx]["uom"] = new_uom

        # Find ingredient rate & UOM
        ing = next((ing for ing in st.session_state.ingredients if ing["name"] == item["name"]), None)
        if ing:
            # Convert ingredient rate to per gram first
            rate_per_gram = ing["rate"]
            if ing["uom"] == "KG":
                rate_per_gram = ing["rate"] / 1000.0

            # Convert qty to grams for cost calculation
            qty_in_grams = item["qty"] * (1000 if new_uom == "KG" else 1)
            cost = qty_in_grams * rate_per_gram
            col4.write(f"Cost: {cost:.2f}")
        else:
            col4.write("Cost: N/A")

        if col5.button("❌", key=f"del_recipe_{item['name']}_{idx}"):
            st.session_state.recipe_items.pop(idx)
            st.experimental_rerun()

with tab3:
    st.header("Recipe Summary")
    if not st.session_state.recipe_items:
        st.write("Add ingredients in Recipe Builder tab.")
    else:
        # Calculate total cost
        total_cost = 0.0
        for item in st.session_state.recipe_items:
            ing = next((ing for ing in st.session_state.ingredients if ing["name"] == item["name"]), None)
            if ing:
                rate_per_gram = ing["rate"]
                if ing["uom"] == "KG":
                    rate_per_gram = ing["rate"] / 1000.0

                qty_in_grams = item["qty"] * (1000 if item["uom"] == "KG" else 1)
                total_cost += qty_in_grams * rate_per_gram

        total_output_kg = st.session_state.get("total_output_kg", 1)
        cost_per_kg = total_cost / total_output_kg if total_output_kg > 0 else 0.0

        st.write(f"Total Cost: {total_cost:.2f}")
        st.write(f"Total Output (KG): {total_output_kg:.2f}")
        st.write(f"Cost per KG: {cost_per_kg:.2f}")
