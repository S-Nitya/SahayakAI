import * as React from "react";
import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";
import { twMerge } from "tailwind-merge";

const buttonVariants = cva(
  "inline-flex items-center justify-center gap-2 rounded-xl font-medium transition-colors disabled:opacity-50 disabled:cursor-wait px-4 py-3 text-sm",
  {
    variants: {
      variant: {
        default: "bg-indigo-600 hover:bg-indigo-700 text-white",
        outline: "border border-slate-200 bg-white hover:bg-slate-50",
        ghost: "text-slate-600 hover:bg-indigo-50 hover:text-indigo-700",
      },
    },
    defaultVariants: { variant: "default" },
  },
);
export function Button({
  variant,
  className,
  asChild = false,
  ...props
}: React.ComponentProps<"button"> &
  VariantProps<typeof buttonVariants> & { asChild?: boolean }) {
  const Comp = asChild ? Slot : "button";
  return (
    <Comp
      data-slot="button"
      className={twMerge(buttonVariants({ variant, className }))}
      {...props}
    />
  );
}
