from fastapi import APIRouter, HTTPException

from app.schemas import ResourceId, Zone


def zone_routes(repo):
    routes = APIRouter(prefix="/api/zones")

    @routes.get("")
    def zones(camera_id: ResourceId | None = None):
        return repo.zones(camera_id)

    def save(body, key=None):
        if not repo.valid_camera(body.camera_id):
            raise HTTPException(404, "Camera not found.")
        saved = repo.save_zone(body, key)
        if not saved:
            raise HTTPException(404, "Zone not found.")
        return saved

    @routes.post("", status_code=201)
    def add(body: Zone):
        return save(body)

    @routes.put("/{key}")
    def edit(key: ResourceId, body: Zone):
        return save(body, key)

    @routes.delete("/{key}", status_code=204)
    def remove(key: ResourceId):
        if not repo.delete_zone(key):
            raise HTTPException(404, "Zone not found.")

    return routes
