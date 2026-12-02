const handler = (event) => {
    const data = JSON.parse(event.body);
    console.log(data);

    return {
        statusCode: 200,
        body: JSON.stringify({message: "Charger created successfully"})
    };
};

export {handler};