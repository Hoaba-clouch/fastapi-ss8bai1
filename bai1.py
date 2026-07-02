from typing import Literal

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, Field


app = FastAPI()


carriers = [
    {"id": 1, "code": "GHN", "name": "Giao Hang Nhanh", "max_weight_capacity": 5000, "status": "ACTIVE"},
    {"id": 2, "code": "GHTK", "name": "Giao Hang Tiet Kiem", "max_weight_capacity": 3000, "status": "ACTIVE"},
    {"id": 3, "code": "VTP", "name": "Viettel Post", "max_weight_capacity": 10000, "status": "SUSPENDED"}
]

shipments = [
    {
        "id": 1,
        "carrier_id": 1,
        "order_reference": "ORD-2026-001",
        "total_weight": 4200,
        "dispatch_date": "2026-07-01",
        "shift": "MORNING"
    }
]


class CreateCarrier(BaseModel):
    code: str = Field(min_length=1, strip_whitespace=True)
    name: str = Field(min_length=3, strip_whitespace=True)
    max_weight_capacity: int = Field(gt=0)
    status: Literal["ACTIVE", "INACTIVE", "SUSPENDED"]


class CreateShipment(BaseModel):
    carrier_id: int
    order_reference: str = Field(min_length=1, strip_whitespace=True)
    total_weight: int
    dispatch_date: str
    shift: Literal["MORNING", "AFTERNOON", "NIGHT"]


def find_carrier_by_id(carrier_id: int):
    for carrier in carriers:
        if carrier["id"] == carrier_id:
            return carrier

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Carrier not found"
    )


@app.get("/carriers", tags=["Carriers"])
def get_carriers(
    keyword: str = Query(default=None),
    status_filter: str = Query(default=None, alias="status"),
    min_weight: int = Query(default=None, gt=0)
):
    result = carriers

    if keyword:
        result = [
            carrier for carrier in result
            if keyword.lower() in carrier["code"].lower()
            or keyword.lower() in carrier["name"].lower()
        ]

    if status_filter:
        result = [
            carrier for carrier in result
            if carrier["status"] == status_filter
        ]

    if min_weight is not None:
        result = [
            carrier for carrier in result
            if carrier["max_weight_capacity"] >= min_weight
        ]

    return result


@app.get("/carriers/{carrier_id}", tags=["Carriers"])
def get_carrier_by_id(carrier_id: int):
    return {
        "status": "success",
        "message": "Lay doi tac van chuyen thanh cong",
        "data": find_carrier_by_id(carrier_id)
    }


@app.post("/carriers", status_code=status.HTTP_201_CREATED, tags=["Carriers"])
def create_carrier(carrier: CreateCarrier):
    for item in carriers:
        if item["code"] == carrier.code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Carrier code already exists"
            )

    new_carrier = {
        "id": len(carriers) + 1,
        "code": carrier.code,
        "name": carrier.name,
        "max_weight_capacity": carrier.max_weight_capacity,
        "status": carrier.status
    }

    carriers.append(new_carrier)

    return {
        "status": "success",
        "message": "Tao doi tac van chuyen thanh cong",
        "data": new_carrier
    }


@app.put("/carriers/{carrier_id}", tags=["Carriers"])
def update_carrier(carrier_id: int, carrier: CreateCarrier):
    carrier_item = find_carrier_by_id(carrier_id)

    for item in carriers:
        if item["code"] == carrier.code and item["id"] != carrier_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Carrier code already exists"
            )

    carrier_item["code"] = carrier.code
    carrier_item["name"] = carrier.name
    carrier_item["max_weight_capacity"] = carrier.max_weight_capacity
    carrier_item["status"] = carrier.status

    return {
        "status": "success",
        "message": "Cap nhat doi tac van chuyen thanh cong",
        "data": carrier_item
    }


@app.delete("/carriers/{carrier_id}", tags=["Carriers"])
def delete_carrier(carrier_id: int):
    carrier = find_carrier_by_id(carrier_id)
    carriers.remove(carrier)

    return {
        "status": "success",
        "message": "Xoa doi tac van chuyen thanh cong"
    }


@app.post("/shipments", status_code=status.HTTP_201_CREATED, tags=["Shipments"])
def create_shipment(shipment: CreateShipment):
    carrier = find_carrier_by_id(shipment.carrier_id)

    if carrier["status"] != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Carrier is not active"
        )

    if shipment.total_weight <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Shipment weight must be greater than 0"
        )

    if shipment.total_weight > carrier["max_weight_capacity"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Shipment weight exceeds carrier capacity"
        )

    for item in shipments:
        if (
            item["carrier_id"] == shipment.carrier_id
            and item["dispatch_date"] == shipment.dispatch_date
            and item["shift"] == shipment.shift
        ):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Carrier already has a shipment in this date and shift"
            )

    new_shipment = {
        "id": len(shipments) + 1,
        "carrier_id": shipment.carrier_id,
        "order_reference": shipment.order_reference,
        "total_weight": shipment.total_weight,
        "dispatch_date": shipment.dispatch_date,
        "shift": shipment.shift
    }

    shipments.append(new_shipment)

    return {
        "status": "success",
        "message": "Tao chuyen giao hang thanh cong",
        "data": new_shipment
    }


@app.get("/shipments", tags=["Shipments"])
def get_shipments():
    return {
        "status": "success",
        "message": "Lay danh sach chuyen giao hang thanh cong",
        "data": shipments
    }
