import { retrieve } from "@/lib/retrieve";

export async function GET(request: Request) {
  const question = new URL(request.url).searchParams.get("q") ?? "";
  if (!question.trim() || question.length > 300) {
    return new Response("Write a short question\n", { status: 400 });
  }
  return Response.json(await retrieve(question));
}
