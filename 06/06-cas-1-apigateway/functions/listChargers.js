const handler = (event) => {
    console.log(event);

    return {
        statusCode: 200,
        body: JSON.stringify({message: "Charger created successfully"})
    };
};

export {handler};