import pytest
from bson import ObjectId
from pydantic import ValidationError
from app.api.services.vehicles_service import VehicleService
from app.schemas.vehicles_input_schemas import PostVehicle, GetVehicles, PatchVehicle

class TestPostVehicleValidation:
    """Test Pydantic validation for PostVehicle schema"""

    def test_post_vehicle_invalid_brand_empty(self):
        """Test that empty brand is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            PostVehicle(
                brand="",  # Empty - min_length=1
                year=2023,
                color="Blue",
                price=50000.0,
                license_plate="ABC1234"
            )
        assert "at least 1 character" in str(exc_info.value)

    def test_post_vehicle_invalid_brand_too_long(self):
        """Test that brand exceeding max length is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            PostVehicle(
                brand="A" * 51,  # Over max_length=50
                year=2023,
                color="Blue",
                price=50000.0,
                license_plate="ABC1234"
            )
        assert "at most 50 characters" in str(exc_info.value)

    def test_post_vehicle_invalid_year_too_old(self):
        """Test that year before 1886 is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            PostVehicle(
                brand="Toyota",
                year=1885,  # Before ge=1886
                color="Blue",
                price=50000.0,
                license_plate="ABC1234"
            )
        assert "greater than or equal to 1886" in str(exc_info.value)

    def test_post_vehicle_invalid_year_future(self):
        """Test that year far in future is rejected"""
        from datetime import datetime
        future_year = datetime.now().year + 2
        
        with pytest.raises(ValidationError) as exc_info:
            PostVehicle(
                brand="Toyota",
                year=future_year,  # Beyond current year + 1
                color="Blue",
                price=50000.0,
                license_plate="ABC1234"
            )
        assert "less than or equal to" in str(exc_info.value)

    def test_post_vehicle_invalid_year_string(self):
        """Test that a non-convertible string for year is rejected"""
        with pytest.raises(ValidationError):
            PostVehicle(
                brand="Toyota",
                year="not-a-year",  # Isso falha na conversão para int
                color="Blue",
                price=50000.0,
                license_plate="ABC1234"
            )
 

    def test_post_vehicle_invalid_color_too_short(self):
        """Test that color shorter than 3 chars is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            PostVehicle(
                brand="Toyota",
                year=2023,
                color="Re",  # min_length=3
                price=50000.0,
                license_plate="ABC1234"
            )
        assert "at least 3 characters" in str(exc_info.value)

    def test_post_vehicle_invalid_price_zero(self):
        """Test that zero price is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            PostVehicle(
                brand="Toyota",
                year=2023,
                color="Blue",
                price=0.0,  # Must be > 0
                license_plate="ABC1234"
            )
        assert "greater than 0" in str(exc_info.value)

    def test_post_vehicle_invalid_price_negative(self):
        """Test that negative price is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            PostVehicle(
                brand="Toyota",
                year=2023,
                color="Blue",
                price=-1000.0,  # Must be > 0
                license_plate="ABC1234"
            )
        assert "greater than 0" in str(exc_info.value)

    def test_post_vehicle_invalid_license_plate_too_short(self):
        """Test that license plate shorter than 2 chars is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            PostVehicle(
                brand="Toyota",
                year=2023,
                color="Blue",
                price=50000.0,
                license_plate="A"  # min_length=2
            )
        assert "at least 2 characters" in str(exc_info.value)

    def test_post_vehicle_invalid_license_plate_too_long(self):
        """Test that license plate exceeding 15 chars is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            PostVehicle(
                brand="Toyota",
                year=2023,
                color="Blue",
                price=50000.0,
                license_plate="A" * 16  # max_length=15
            )
        assert "at most 15 characters" in str(exc_info.value)

    def test_post_vehicle_invalid_license_plate_special_chars(self):
        """Test that license plate with invalid special chars is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            PostVehicle(
                brand="Toyota",
                year=2023,
                color="Blue",
                price=50000.0,
                license_plate="ABC@#1234"  # pattern=^[A-Z0-9\-\s]+$
            )
        assert "String should match pattern" in str(exc_info.value)

    def test_post_vehicle_license_plate_normalized(self):
        """Test that license plate is normalized to uppercase"""
        payload = PostVehicle(
            brand="Toyota",
            year=2023,
            color="Blue",
            price=50000.0,
            license_plate="abc1234"  # Lowercase
        )
        assert payload.license_plate == "ABC1234"

    def test_post_vehicle_license_plate_with_spaces_trimmed(self):
        """Test that license plate spaces are preserved but trimmed"""
        payload = PostVehicle(
            brand="Toyota",
            year=2023,
            color="Blue",
            price=50000.0,
            license_plate="  ABC-1234  "
        )
        assert payload.license_plate == "ABC-1234"


class TestGetVehiclesValidation:
    """Test Pydantic validation for GetVehicles schema"""

    def test_get_vehicles_invalid_page_zero(self):
        """Test that page=0 is rejected (minimum is 1)"""
        with pytest.raises(ValidationError) as exc_info:
            GetVehicles(page=0)  # ge=1
        assert "greater than or equal to 1" in str(exc_info.value)

    def test_get_vehicles_invalid_page_negative(self):
        """Test that negative page is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            GetVehicles(page=-1)  # ge=1
        assert "greater than or equal to 1" in str(exc_info.value)

    def test_get_vehicles_invalid_limit_zero(self):
        """Test that limit=0 is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            GetVehicles(limit=0)  # ge=1
        assert "greater than or equal to 1" in str(exc_info.value)

    def test_get_vehicles_invalid_limit_exceeds_max(self):
        """Test that limit > 100 is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            GetVehicles(limit=101)  # le=100
        assert "less than or equal to 100" in str(exc_info.value)

    def test_get_vehicles_invalid_min_price_negative(self):
        """Test that negative min_price is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            GetVehicles(min_price=-100.0)  # ge=0
        assert "greater than or equal to 0" in str(exc_info.value)

    def test_get_vehicles_invalid_max_price_negative(self):
        """Test that negative max_price is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            GetVehicles(max_price=-100.0)  # ge=0
        assert "greater than or equal to 0" in str(exc_info.value)

    def test_get_vehicles_invalid_price_range(self):
        """Test that min_price > max_price is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            GetVehicles(min_price=50000.0, max_price=10000.0)
        assert "min_price cannot be greater than max_price" in str(exc_info.value)

    def test_get_vehicles_invalid_sort_order(self):
        """Test that invalid sort_order is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            GetVehicles(sort_order="invalid")  # Only "asc" or "desc"
        assert "Input should be 'asc' or 'desc'" in str(exc_info.value)

    def test_get_vehicles_invalid_sort_by_field(self):
        """Test that invalid sort_by field is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            GetVehicles(sort_by="invalid_field")  # Only brand, year, color, price
        assert "Input should be 'brand', 'year', 'color' or 'price'" in str(exc_info.value)

    def test_get_vehicles_valid_sort_by_options(self):
        """Test all valid sort_by options"""
        valid_fields = ["brand", "year", "color", "price"]
        for field in valid_fields:
            params = GetVehicles(sort_by=field)
            assert params.sort_by == field


class TestPatchVehicleValidation:
    """Test Pydantic validation for PatchVehicle schema"""

    def test_patch_vehicle_invalid_id_format(self):
        """Test that invalid ObjectId format is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            PatchVehicle(
                id="not_a_valid_id",
                brand="Toyota"
            )
        assert "Invalid ObjectId format" in str(exc_info.value)

    def test_patch_vehicle_valid_id_24_hex(self):
        """Test that valid 24-char hex ID is accepted"""
        valid_id = str(ObjectId())
        patch = PatchVehicle(
            id=valid_id,
            brand="Toyota"
        )
        assert isinstance(patch.id, ObjectId)

    def test_patch_vehicle_id_too_short(self):
        """Test that ID shorter than 24 chars is rejected"""
        with pytest.raises(ValidationError) as exc_info:
            PatchVehicle(
                id="123456789",  # Not 24 chars
                brand="Toyota"
            )
        assert "Invalid ObjectId format" in str(exc_info.value)

    def test_patch_vehicle_optional_fields_all_none(self):
        """Test that all fields can be None (partial update)"""
        valid_id = str(ObjectId())
        patch = PatchVehicle(id=valid_id)
        assert patch.brand is None
        assert patch.year is None
        assert patch.color is None
        assert patch.price is None
        assert patch.license_plate is None

    def test_patch_vehicle_invalid_brand_empty(self):
        """Test that empty brand is rejected when provided"""
        valid_id = str(ObjectId())
        with pytest.raises(ValidationError) as exc_info:
            PatchVehicle(id=valid_id, brand="")
        assert "at least 1 character" in str(exc_info.value)

    def test_patch_vehicle_invalid_price_zero(self):
        """Test that zero price is rejected when provided"""
        valid_id = str(ObjectId())
        with pytest.raises(ValidationError) as exc_info:
            PatchVehicle(id=valid_id, price=0.0)
        assert "greater than 0" in str(exc_info.value)

    def test_patch_vehicle_invalid_license_plate_invalid_chars(self):
        """Test that license plate with invalid chars is rejected"""
        valid_id = str(ObjectId())
        with pytest.raises(ValidationError) as exc_info:
            PatchVehicle(id=valid_id, license_plate="abc@#123")
        assert "String should match pattern" in str(exc_info.value)

    def test_patch_vehicle_license_plate_normalized(self):
        """Test that license plate is normalized to uppercase"""
        valid_id = str(ObjectId())
        patch = PatchVehicle(id=valid_id, license_plate="abc-123")
        assert patch.license_plate == "ABC-123"

    def test_patch_vehicle_using_id_alias(self):
        """Test that _id alias works"""
        valid_id = str(ObjectId())
        patch = PatchVehicle(_id=valid_id, brand="Tesla")
        assert isinstance(patch.id, ObjectId)
        assert patch.brand == "Tesla"