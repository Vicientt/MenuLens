import { redirect } from "next/navigation";

export default function SavedRestaurantsRedirect() {
  redirect("/favorites");
}
