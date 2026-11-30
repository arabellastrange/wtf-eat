import pandas as pd 
## hidden dependencies for reading from HuggingFace Hub
import fsspec
import huggingface_hub
import os.path as path

recipe_df = pd.DataFrame()

def set_dataframe(): 
    global recipe_df
    if(path.exists("./data/recipes.csv")):
        print(f"Fetching dataframe from local file")
        recipe_df = pd.read_csv("./data/recipes.csv", low_memory=False)
    else:
        print(f"Fetching dataframe from HuggingFace")
        recipe_df = pd.read_csv("hf://datasets/AkashPS11/recipes_data_food.com/recipes.csv", low_memory=False)
        recipe_df.to_csv("./data/recipes.csv", index=False)
        print(f"Saved dataframe to local file")
    
    print(f"Filtering dataframe for empty ingredients")
    #TODO filters too much >> handle
    recipe_df = recipe_df.dropna(subset=['RecipeIngredientParts'])
    recipe_df = recipe_df[['AuthorName', 'TotalTime', 'Keywords', 'Name',
                            'RecipeIngredientParts', 'RecipeIngredientQuantities', 
                            'RecipeInstructions']]
    print(f"Number of recipes found: {len(recipe_df)}")


def search_recipes(ingredients: list) -> pd.DataFrame:
    print(f"Searching for recipes with ingredients: {ingredients}")
    # todo handle unmatched ingredient subset vs must contain all ingredients?
    
    matching_set = pd.Series()
    for ingredient in ingredients:
        matching_set = pd.concat([matching_set, recipe_df[recipe_df['RecipeIngredientParts'].str
                                 .contains(ingredient, case=False)]])
    
    # duplicate recipes contain more of the ingredients (not ALL!)
    matching_recipes = matching_set.loc[matching_set.duplicated(keep='first')]
    
    print(f"Number of matching recipes found: {len(matching_recipes)}")
    
    if len(matching_recipes) == 0:
        if matching_set.empty:
            print(f"No recipes found with any of the ingredients: {ingredients}")
            return pd.DataFrame()
        else: 
            # if i can't find any recipes with more than one ingredient, return 3 random recipes with at least one ingredient
            print(f"Returning 3 random recipes with at least one of the ingredients: {ingredients}")
            return matching_set.sample(n=3)
    else: 
        if len(matching_recipes) < 3:
            return matching_recipes
        else:
            print(f"Returning 3 random recipes with at least two of the ingredients: {ingredients}")
            return matching_recipes.sample(n=3)
    # TODO FIX TypeError: '<' not supported between instances of 'str' and 'int' when serializing list item 0YPE