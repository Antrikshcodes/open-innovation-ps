"use client";
import { Dialog as Primitive } from "radix-ui";
import { X } from "lucide-react";
import { Button } from "./button";
export function Dialog({
  title,
  description,
  children,
  close,
}: {
  title: string;
  description: string;
  children: React.ReactNode;
  close: () => void;
}) {
  return (
    <Primitive.Root
      open
      onOpenChange={(open) => {
        if (!open) close();
      }}
    >
      <Primitive.Portal>
        <Primitive.Overlay className="scrim" />
        <Primitive.Content className="modal panel">
          <div className="row">
            <Primitive.Title>{title}</Primitive.Title>
            <Primitive.Close asChild>
              <Button variant="ghost" size="icon" aria-label="Close">
                <X />
              </Button>
            </Primitive.Close>
          </div>
          <Primitive.Description className="muted">
            {description}
          </Primitive.Description>
          {children}
        </Primitive.Content>
      </Primitive.Portal>
    </Primitive.Root>
  );
}
