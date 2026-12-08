# Generate the next sequential ID for a given model using its specified prefix.
def generate_id(db,model,prefix):
    # Retrieve the existing IDs from the database.
    existing_ids=db.query(model.id).all()

    numbers=[]

    # Extract the numeric portions of IDs that match the given prefix.
    for row in existing_ids:
        value=row[0]

        if value  and value.startswith(prefix):
            try:
                numbers.append(int(value[len(prefix):]))

            # Ignore IDs that do not contain a valid numeric suffix.
            except ValueError:
                continue

    # Find the next available number after the highest existing ID.
    next_number=max(numbers,default=0)+1

    # Return the generated ID with its original prefix.
    return f"{prefix}{next_number}"
