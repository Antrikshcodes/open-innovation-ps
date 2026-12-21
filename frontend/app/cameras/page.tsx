"use client";
import { Suspense, useState } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import Link from "next/link";
import { Cctv, Video, Plus, Trash2, RefreshCw } from "lucide-react";
import { Heading, Badge, Empty, ErrorBox } from "@/components/common";
import { Button } from "@/components/ui/button";
import { Dialog } from "@/components/ui/dialog";
import { useSystem } from "@/components/shell";
import {
  api,
  save,
  cameraError,
  discover,
  type Camera,
  useData,
} from "@/lib/api";

function Cameras() {
  const params = useSearchParams(),
    router = useRouter();
  const { interval } = useSystem();
  const { data, error, reload } = useData<Camera[]>("/api/cameras", interval);
  const [removing, remove] = useState<Camera | null>(null),
    [devices, set] = useState<MediaDeviceInfo[]>([]);
  const [failure, fail] = useState(""),
    [busy, wait] = useState(false);
  const setup = params.has("setup");
  function close() {
    remove(null);
    fail("");
    if (setup) router.replace("/cameras");
  }
  async function act(action: () => Promise<unknown>, done = true) {
    wait(true);
    fail("");
    try {
      await action();
      if (done) {
        close();
        reload();
      }
    } catch (e) {
      fail(cameraError(e));
    } finally {
      wait(false);
    }
  }
  return (
    <>
      <Heading
        title="Cameras"
        subtitle="Manage browser cameras connected to this workstation."
      >
        <Button asChild>
          <Link href="/cameras?setup=1">
            <Plus />
            Add camera
          </Link>
        </Button>
      </Heading>
      <ErrorBox error={error} retry={reload} />
      {data?.length === 0 ? (
        <section className="panel">
          <Empty
            icon={Cctv}
            title="No cameras registered"
            body="Add a built-in or USB webcam and give it a site location."
          />
        </section>
      ) : (
        <div className="camera-cards">
          {data?.map((c) => (
            <section key={c.id} className="panel padded controls">
              <div className="row">
                <div className="tile-icon blue">
                  <Cctv size={20} />
                </div>
                <Badge value={c.status} />
              </div>
              <div>
                <h2>{c.name}</h2>
                <p className="muted">{c.location}</p>
              </div>
              <div className="row">
                <Button asChild variant="outline">
                  <Link href={"/monitor?camera=" + c.id}>
                    <Video />
                    Monitor
                  </Link>
                </Button>
                <Button
                  size="icon"
                  variant="ghost"
                  disabled={c.status === "Live"}
                  onClick={() => remove(c)}
                  aria-label={"Remove " + c.name}
                >
                  <Trash2 />
                </Button>
              </div>
            </section>
          ))}
        </div>
      )}
      <p className="footnote">
        Idle means there is no registered monitoring session. Browser device IDs
        can change when permissions are reset.
      </p>
      {setup && (
        <Dialog
          close={close}
          title="Add camera"
          description="Allow camera access to list available inputs. The scan stops the stream immediately."
        >
          <form
            className="controls"
            onSubmit={(e) => {
              e.preventDefault();
              const body = Object.fromEntries(new FormData(e.currentTarget));
              act(() => save("/api/cameras", body));
            }}
          >
            <label>
              Camera name
              <input
                name="name"
                required
                maxLength={120}
                placeholder="North entrance"
              />
            </label>
            <label>
              Site location
              <input
                name="location"
                required
                maxLength={120}
                placeholder="Loading area"
              />
            </label>
            <Button
              type="button"
              variant="outline"
              disabled={busy}
              onClick={() =>
                act(async () => {
                  const list = await discover();
                  set(list);
                  if (!list.length) fail("No video inputs available.");
                }, false)
              }
            >
              <RefreshCw />
              Scan for cameras
            </Button>
            {!!devices.length && (
              <label>
                Video input
                <select required name="device_id" defaultValue="">
                  <option disabled value="">
                    Select camera
                  </option>
                  {devices.map((d, i) => (
                    <option key={d.deviceId} value={d.deviceId}>
                      {d.label || "Webcam " + (i + 1)}
                    </option>
                  ))}
                </select>
              </label>
            )}
            <ErrorBox error={failure} />
            <Button disabled={!devices.length || busy}>Save camera</Button>
          </form>
        </Dialog>
      )}
      {removing && (
        <Dialog
          close={close}
          title={"Remove " + removing.name + "?"}
          description="This removes the camera and its zones. Existing incidents and evidence remain in the configured store."
        >
          <ErrorBox error={failure} />
          <div className="actions">
            <Button variant="outline" onClick={close}>
              Cancel
            </Button>
            <Button
              variant="destructive"
              disabled={busy}
              onClick={() =>
                act(() =>
                  api("/api/cameras/" + removing.id, { method: "DELETE" }),
                )
              }
            >
              Remove camera
            </Button>
          </div>
        </Dialog>
      )}
    </>
  );
}
export default function Page() {
  return (
    <Suspense>
      <Cameras />
    </Suspense>
  );
}
