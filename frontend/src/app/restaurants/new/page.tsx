import { redirect } from "next/navigation";

export default function NewRestaurantRedirect() {
  redirect("/search");
}
