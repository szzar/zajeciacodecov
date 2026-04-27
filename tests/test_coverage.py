from src.manager import Manager
from src.models import Apartment, Bill, Parameters, Tenant, ApartmentEvent, TenantBlacklistEntry, TenantSettlement, Transfer, ApartmentSettlement

import pytest
import json
from typing import List

@pytest.fixture
def setup_manager(tmp_path):
    apartments_data = {
        "apt-1": {
            "key": "apt-1",
            "name": "Test",
            "location": "Polanka",
            "area_m2": 50.0,
            "rooms": {}}
    }
    
    apt_file = tmp_path/"apartments.json"
    apt_file.write_text(json.dumps(apartments_data))
    
    tenants_file = tmp_path/"tenants.json"
    tenants_file.write_text(json.dumps({}))
    
    transfers_file = tmp_path/"transfers.json"
    transfers_file.write_text(json.dumps([]))
    
    bills_file = tmp_path/"bills.json"
    bills_file.write_text(json.dumps([]))
    
    blacklist_file = tmp_path/"blacklist.json"
    blacklist_file.write_text(json.dumps([]))
    
    events_file = tmp_path/"apartment_events.json"
    events_file.write_text(json.dumps([]))

    params = Parameters(
        apartments_json_path=str(apt_file),
        tenants_json_path=str(tenants_file),
        transfers_json_path=str(transfers_file),
        bills_json_path=str(bills_file),
        tenants_blacklist_json_path=str(blacklist_file),
        apartment_events_json_path=str(events_file))
    
    manager = Manager(params)
    return manager, events_file

def test_load_additional_data(setup_manager):
    manager, events_file = setup_manager
    
    events_data = [{
            "date": "2023-10-01",
            "apartment": "apt-1",
            "description": "Uszkodzony zamek",
            "solved": False}
    ]
    events_file.write_text(json.dumps(events_data))
    manager.load_additional_data()
    
    assert len(manager.apartment_events) == 1
    assert manager.apartment_events[0].apartment == "apt-1"
    assert manager.apartment_events[0].description == "Uszkodzony zamek"


def test_generate_apartment_events_report_unsolved(setup_manager):
    manager, unimp = setup_manager
    
    manager.apartment_events = [
        ApartmentEvent(date="2023-01-01", apartment="apt-1", description="Cieknie kran", solved=False),
        ApartmentEvent(date="2023-01-02", apartment="apt-1", description="Nie ma prądu", solved=True),
        ApartmentEvent(date="2023-01-03", apartment="apt-2", description="Inny apartament", solved=False),
    ]
    
    report = manager.generate_apartment_events_report("apt-1")
    
    assert len(report) == 1
    assert report[0].description == "Cieknie kran"
    assert report[0].solved is False


def test_generate_apartment_events_report_all(setup_manager):
    manager, unimp =setup_manager
    
    manager.apartment_events = [
        ApartmentEvent(date="2023-01-01",apartment= "apt-1", description="Cieknie kran", solved=False),
        ApartmentEvent(date="2023-01-02", apartment="apt-1", description="Nie ma prądu", solved=True)
    ]
    
    report = manager.generate_apartment_events_report("apt-1", only_unsolved=False)
    
    assert len(report) == 2


def test_generate_apartment_events_report_invalid_apartment(setup_manager):

    manager, unimp = setup_manager

    with pytest.raises(ValueError, match="Apartment key does not exist"):
        manager.generate_apartment_events_report("NOT_EXISTING")