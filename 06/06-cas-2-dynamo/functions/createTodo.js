
import { DynamoDBClient } from "@aws-sdk/client-dynamodb";
import {
  DynamoDBDocumentClient,
  PutCommand
} from "@aws-sdk/lib-dynamodb";

const client = new DynamoDBClient({});
const docClient = DynamoDBDocumentClient.from(client);

const handler = async (event) => {
  console.log("createTodo called");
  console.log("Body:", event.body ?? null);

  const body = JSON.parse(event.body ?? "{}");

  const todo = {
    id: crypto.randomUUID(),
    description: body.description ?? null,
    done: false
  };

  await docClient.send(
    new PutCommand({
      TableName: "todoTable",
      Item: todo
    })
  );

  return {
    statusCode: 201,
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      message: "Todo created successfully",
      todo
    })
  };
};

export { handler };
