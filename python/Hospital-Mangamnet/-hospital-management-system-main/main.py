import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, simpledialog
import os
import json
import pickle
from datetime import datetime, timedelta
from collections import deque, defaultdict
import hashlib
import random
import csv
from decimal import Decimal


class StorageManager:
    def __init__(self):
        self.base_storage_path = "hospital_storage"
        self.create_storage_structure()
    
    def create_storage_structure(self):
        """Create complete folder structure for hospital data"""
        folders = [
            'patients', 'doctors', 'nurses', 'appointments', 
            'departments', 'rooms', 'medical_records', 'bills',
            'pharmacy', 'lab_tests', 'insurance', 'emergency_contacts',
            'ambulance', 'feedback', 'staff_leave', 'shift_scheduler',
            'reports', 'backups'
        ]
        
        for folder in folders:
            os.makedirs(os.path.join(self.base_storage_path, folder), exist_ok=True)
    
    def save_data(self, category, filename, data):
        """Save data to JSON file in appropriate category folder"""
        filepath = os.path.join(self.base_storage_path, category, f"{filename}.json")
        try:
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2, default=str)
            return True
        except Exception as e:
            print(f"Error saving {category}/{filename}: {e}")
            return False
    
    def load_data(self, category, filename):
        """Load data from JSON file"""
        filepath = os.path.join(self.base_storage_path, category, f"{filename}.json")
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading {category}/{filename}: {e}")
        return None
    
    def load_all(self, category):
        """Load all files from a category"""
        folder_path = os.path.join(self.base_storage_path, category)
        data = {}
        if os.path.exists(folder_path):
            for filename in os.listdir(folder_path):
                if filename.endswith('.json'):
                    key = filename[:-5]  # Remove .json extension
                    data[key] = self.load_data(category, key)
        return data
    
    def delete_data(self, category, filename):
        """Delete a data file"""
        filepath = os.path.join(self.base_storage_path, category, f"{filename}.json")
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
        return False
    
    def get_next_id(self, category, prefix):
        """Generate next ID for a category"""
        existing = self.load_all(category)
        if not existing:
            return f"{prefix}001"
        
        numbers = []
        for key in existing.keys():
            if key.startswith(prefix):
                try:
                    num = int(key[len(prefix):])
                    numbers.append(num)
                except:
                    continue
        
        if numbers:
            next_num = max(numbers) + 1
        else:
            next_num = 1
            
        return f"{prefix}{next_num:03d}"

# ==================== CORE HOSPITAL CLASSES ====================
class Person:
    def __init__(self, id, name, contact, address, dob, gender):
        self.id = id
        self.name = name
        self.contact = contact
        self.address = address
        self.dob = dob
        self.gender = gender
        self.created_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

class Patient(Person):
    def __init__(self, id, name, contact, address, dob, gender, blood_group, emergency_contact):
        super().__init__(id, name, contact, address, dob, gender)
        self.blood_group = blood_group
        self.emergency_contact = emergency_contact
        self.admission_date = None
        self.discharge_date = None
        self.assigned_doctor = None
        self.room_number = None
        self.medical_history = []
        self.bills = []
        self.insurance_info = {}
        self.status = "Registered"  # Registered, Admitted, Discharged, Critical
        self.allergies = []
        self.current_medications = []
        self.vital_signs = {}

class Doctor(Person):
    def __init__(self, id, name, contact, address, dob, gender, specialization, license_no, qualification):
        super().__init__(id, name, contact, address, dob, gender)
        self.specialization = specialization
        self.license_no = license_no
        self.qualification = qualification
        self.department = None
        self.shift = "Morning"
        self.salary = 0
        self.patients_assigned = []
        self.available = True
        self.consultation_fee = 500
        self.experience = 0

class Nurse(Person):
    def __init__(self, id, name, contact, address, dob, gender, license_no, qualification):
        super().__init__(id, name, contact, address, dob, gender)
        self.license_no = license_no
        self.qualification = qualification
        self.department = None
        self.shift = "Morning"
        self.assigned_patients = []
        self.salary = 0

class Department:
    def __init__(self, id, name, description, head_doctor):
        self.id = id
        self.name = name
        self.description = description
        self.head_doctor = head_doctor
        self.doctors = []
        self.nurses = []
        self.rooms = []
        self.services = []

class Room:
    def __init__(self, number, room_type, capacity, rate_per_day, floor, wing):
        self.number = number
        self.room_type = room_type  # General, ICU, Private, Semi-Private, Emergency
        self.capacity = capacity
        self.rate_per_day = rate_per_day
        self.floor = floor
        self.wing = wing
        self.available = True
        self.current_patients = []
        self.nurse_assigned = None
        self.amenities = []

class Appointment:
    def __init__(self, id, patient_id, doctor_id, appointment_date, purpose, priority="Normal"):
        self.id = id
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.appointment_date = appointment_date
        self.purpose = purpose
        self.priority = priority
        self.status = "Scheduled"  # Scheduled, Completed, Cancelled, No-Show
        self.notes = ""
        self.diagnosis = ""
        self.prescription = []
        self.fee_paid = False

class MedicalRecord:
    def __init__(self, id, patient_id, doctor_id, diagnosis, treatment, medication, record_type):
        self.id = id
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.diagnosis = diagnosis
        self.treatment = treatment
        self.medication = medication
        self.record_type = record_type  # Consultation, Surgery, Follow-up, Emergency
        self.vital_signs = {}
        self.lab_tests = []
        self.notes = ""
        self.follow_up_date = None

class Billing:
    def __init__(self, bill_id, patient_id, bill_date):
        self.bill_id = bill_id
        self.patient_id = patient_id
        self.bill_date = bill_date
        self.items = []
        self.total_amount = Decimal('0.00')
        self.tax = Decimal('0.00')
        self.discount = Decimal('0.00')
        self.final_amount = Decimal('0.00')
        self.payment_status = "Pending"  # Pending, Paid, Partial, Overdue
        self.payment_method = ""
        self.paid_amount = Decimal('0.00')
        self.due_date = None

class PharmacyItem:
    def __init__(self, medicine_id, name, manufacturer, price, quantity, expiry_date, category, prescription_required=False):
        self.medicine_id = medicine_id
        self.name = name
        self.manufacturer = manufacturer
        self.price = Decimal(str(price))
        self.quantity = quantity
        self.expiry_date = expiry_date
        self.category = category
        self.prescription_required = prescription_required
        self.supplier = ""
        self.batch_number = ""

class LabTest:
    def __init__(self, test_id, test_name, patient_id, doctor_id, test_date, sample_type):
        self.test_id = test_id
        self.test_name = test_name
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.test_date = test_date
        self.sample_type = sample_type
        self.result = ""
        self.status = "Pending"  # Pending, In-Progress, Completed, Cancelled
        self.cost = Decimal('0.00')
        self.normal_range = ""
        self.technician = ""
        self.report_date = None

class Insurance:
    def __init__(self, policy_no, patient_id, provider_name, coverage_amount, expiry_date, policy_type):
        self.policy_no = policy_no
        self.patient_id = patient_id
        self.provider_name = provider_name
        self.coverage_amount = Decimal(str(coverage_amount))
        self.expiry_date = expiry_date
        self.policy_type = policy_type  # Individual, Family, Corporate
        self.claimed_amount = Decimal('0.00')
        self.premium = Decimal('0.00')
        self.deductible = Decimal('0.00')

class EmergencyContact:
    def __init__(self, id, patient_id, name, relationship, contact, address, priority=1):
        self.id = id
        self.patient_id = patient_id
        self.name = name
        self.relationship = relationship
        self.contact = contact
        self.address = address
        self.priority = priority  # 1: Primary, 2: Secondary

class Ambulance:
    def __init__(self, id, driver_name, contact, vehicle_number, vehicle_type, status):
        self.id = id
        self.driver_name = driver_name
        self.contact = contact
        self.vehicle_number = vehicle_number
        self.vehicle_type = vehicle_type  # Basic, Advanced, Mobile ICU
        self.status = status  # Available, On-call, Maintenance, Unavailable
        self.current_location = ""
        self.last_maintenance = None
        self.next_maintenance = None

class Feedback:
    def __init__(self, id, patient_id, rating, comments, category, date):
        self.id = id
        self.patient_id = patient_id
        self.rating = rating  # 1-5
        self.comments = comments
        self.category = category  # Doctor, Nurse, Facility, Service, Other
        self.date = date
        self.status = "New"  # New, Reviewed, Actioned

class StaffLeave:
    def __init__(self, id, staff_id, staff_type, start_date, end_date, reason, leave_type):
        self.id = id
        self.staff_id = staff_id
        self.staff_type = staff_type  # Doctor, Nurse, Other
        self.start_date = start_date
        self.end_date = end_date
        self.reason = reason
        self.leave_type = leave_type  # Sick, Casual, Emergency, Vacation
        self.status = "Pending"  # Pending, Approved, Rejected
        self.approved_by = ""

class ShiftScheduler:
    def __init__(self, id, staff_id, staff_type, shift_date, shift_type, department):
        self.id = id
        self.staff_id = staff_id
        self.staff_type = staff_type
        self.shift_date = shift_date
        self.shift_type = shift_type  # Morning, Evening, Night
        self.assigned_department = department
        self.status = "Scheduled"  # Scheduled, Completed, Cancelled

# ==================== HOSPITAL MANAGEMENT SYSTEM ====================
class HospitalManagementSystem:
    def __init__(self):
        self.storage = StorageManager()
        self.patients = {}
        self.doctors = {}
        self.nurses = {}
        self.departments = {}
        self.rooms = {}
        self.appointments = {}
        self.medical_records = {}
        self.bills = {}
        self.pharmacy_items = {}
        self.lab_tests = {}
        self.insurance_policies = {}
        self.emergency_contacts = {}
        self.ambulances = {}
        self.feedbacks = {}
        self.staff_leaves = {}
        self.shift_schedules = {}
        
        # Service catalogs
        self.medical_services = {
            "consultation": {"name": "Doctor Consultation", "cost": 500},
            "emergency_consultation": {"name": "Emergency Consultation", "cost": 1000},
            "follow_up": {"name": "Follow-up Visit", "cost": 300},
            "ward_round": {"name": "Ward Round", "cost": 200},
        }
        
        self.lab_tests_catalog = {
            "blood_cbc": {"name": "Complete Blood Count", "cost": 400, "sample": "Blood"},
            "blood_glucose": {"name": "Blood Glucose", "cost": 200, "sample": "Blood"},
            "lipid_profile": {"name": "Lipid Profile", "cost": 600, "sample": "Blood"},
            "urine_routine": {"name": "Urine Routine", "cost": 150, "sample": "Urine"},
            "xray_chest": {"name": "Chest X-Ray", "cost": 800, "sample": "X-Ray"},
            "ecg": {"name": "ECG", "cost": 500, "sample": "ECG"},
            "mri_brain": {"name": "MRI Brain", "cost": 5000, "sample": "MRI"},
            "ct_scan": {"name": "CT Scan", "cost": 3000, "sample": "CT"},
        }
        
        self.load_initial_data()
    
    def load_initial_data(self):
        """Load initial data for demonstration"""
        # Load sample doctors
        sample_doctors = [
            {"id": "D001", "name": "Dr. John Smith", "contact": "1234567890", "specialization": "Cardiology", 
             "qualification": "MD, DM Cardiology", "gender": "Male", "consultation_fee": 800},
            {"id": "D002", "name": "Dr. Sarah Johnson", "contact": "1234567891", "specialization": "Neurology",
             "qualification": "MD, DM Neurology", "gender": "Female", "consultation_fee": 900},
            {"id": "D003", "name": "Dr. Mike Brown", "contact": "1234567892", "specialization": "Pediatrics",
             "qualification": "MD, DCH", "gender": "Male", "consultation_fee": 600},
            {"id": "D004", "name": "Dr. Emily Davis", "contact": "1234567893", "specialization": "Orthopedics",
             "qualification": "MS Orthopedics", "gender": "Female", "consultation_fee": 700},
            {"id": "D005", "name": "Dr. Robert Wilson", "contact": "1234567894", "specialization": "Dermatology",
             "qualification": "MD Dermatology", "gender": "Male", "consultation_fee": 550},
        ]
        
        for doc_data in sample_doctors:
            doctor = Doctor(
                doc_data["id"], doc_data["name"], doc_data["contact"], 
                "123 Hospital St, Medical City", "1980-01-01", doc_data["gender"],
                doc_data["specialization"], f"LIC{doc_data['id']}", doc_data["qualification"]
            )
            doctor.consultation_fee = doc_data["consultation_fee"]
            self.doctors[doc_data["id"]] = doctor
            self.storage.save_data("doctors", doc_data["id"], self.doctor_to_dict(doctor))
        
        # Load sample departments
        sample_departments = [
            {"id": "DEP001", "name": "Cardiology", "description": "Heart and cardiovascular diseases", "head_doctor": "D001"},
            {"id": "DEP002", "name": "Neurology", "description": "Brain and nervous system disorders", "head_doctor": "D002"},
            {"id": "DEP003", "name": "Pediatrics", "description": "Child healthcare", "head_doctor": "D003"},
            {"id": "DEP004", "name": "Orthopedics", "description": "Bone and joint diseases", "head_doctor": "D004"},
            {"id": "DEP005", "name": "Dermatology", "description": "Skin and related diseases", "head_doctor": "D005"},
            {"id": "DEP006", "name": "Emergency", "description": "Emergency care unit", "head_doctor": "D001"},
        ]
        
        for dep_data in sample_departments:
            department = Department(dep_data["id"], dep_data["name"], dep_data["description"], dep_data["head_doctor"])
            self.departments[dep_data["id"]] = department
            self.storage.save_data("departments", dep_data["id"], self.department_to_dict(department))
        
        # Load sample rooms
        room_types = ["General", "ICU", "Private", "Semi-Private", "Emergency"]
        rates = [2000, 8000, 5000, 3500, 10000]
        
        for i in range(1, 31):
            room_type = room_types[(i-1) % len(room_types)]
            rate = rates[(i-1) % len(rates)]
            floor = (i-1) // 6 + 1
            wing = ["A", "B", "C", "D", "E"][(i-1) % 5]
            
            room = Room(f"R{i:03d}", room_type, 2 if room_type == "General" else 1, rate, floor, wing)
            if room_type == "ICU":
                room.amenities = ["Ventilator", "Monitor", "Oxygen", "Suction"]
            elif room_type == "Private":
                room.amenities = ["TV", "AC", "Private Bathroom", "WiFi"]
            elif room_type == "Emergency":
                room.amenities = ["Emergency Equipment", "Monitor", "Oxygen", "Defibrillator"]
                
            self.rooms[room.number] = room
            self.storage.save_data("rooms", room.number, self.room_to_dict(room))
        
        # Load sample pharmacy items
        sample_medicines = [
            {"name": "Paracetamol", "manufacturer": "MediCorp", "price": 50, "quantity": 1000, "category": "Analgesic"},
            {"name": "Amoxicillin", "manufacturer": "PharmaPlus", "price": 120, "quantity": 500, "category": "Antibiotic"},
            {"name": "Atorvastatin", "manufacturer": "HealthCare", "price": 80, "quantity": 300, "category": "Cardiac"},
            {"name": "Insulin", "manufacturer": "Diabeto", "price": 450, "quantity": 200, "category": "Diabetes"},
            {"name": "Ventolin", "manufacturer": "AsthmaCare", "price": 280, "quantity": 150, "category": "Respiratory"},
        ]
        
        for i, med_data in enumerate(sample_medicines, 1):
            medicine = PharmacyItem(
                f"MED{i:03d}", med_data["name"], med_data["manufacturer"], med_data["price"],
                med_data["quantity"], "2025-12-31", med_data["category"]
            )
            self.pharmacy_items[medicine.medicine_id] = medicine
            self.storage.save_data("pharmacy", medicine.medicine_id, self.pharmacy_to_dict(medicine))
        
        # Load sample ambulances
        sample_ambulances = [
            {"id": "AMB001", "driver": "Raj Kumar", "contact": "9876543210", "vehicle": "KA01AB1234", "type": "Advanced"},
            {"id": "AMB002", "driver": "Suresh Patel", "contact": "9876543211", "vehicle": "KA01CD5678", "type": "Basic"},
            {"id": "AMB003", "driver": "Anita Sharma", "contact": "9876543212", "vehicle": "KA01EF9012", "type": "Mobile ICU"},
        ]
        
        for amb_data in sample_ambulances:
            ambulance = Ambulance(
                amb_data["id"], amb_data["driver"], amb_data["contact"],
                amb_data["vehicle"], amb_data["type"], "Available"
            )
            self.ambulances[amb_data["id"]] = ambulance
            self.storage.save_data("ambulance", amb_data["id"], self.ambulance_to_dict(ambulance))
    
    # ==================== CONVERSION METHODS ====================
    def patient_to_dict(self, patient):
        return {
            'id': patient.id,
            'name': patient.name,
            'contact': patient.contact,
            'address': patient.address,
            'dob': patient.dob,
            'gender': patient.gender,
            'blood_group': patient.blood_group,
            'emergency_contact': patient.emergency_contact,
            'admission_date': patient.admission_date,
            'discharge_date': patient.discharge_date,
            'assigned_doctor': patient.assigned_doctor,
            'room_number': patient.room_number,
            'medical_history': patient.medical_history,
            'bills': patient.bills,
            'insurance_info': patient.insurance_info,
            'status': patient.status,
            'allergies': patient.allergies,
            'current_medications': patient.current_medications,
            'vital_signs': patient.vital_signs,
            'created_date': patient.created_date
        }
    
    def doctor_to_dict(self, doctor):
        return {
            'id': doctor.id,
            'name': doctor.name,
            'contact': doctor.contact,
            'address': doctor.address,
            'dob': doctor.dob,
            'gender': doctor.gender,
            'specialization': doctor.specialization,
            'license_no': doctor.license_no,
            'qualification': doctor.qualification,
            'department': doctor.department,
            'shift': doctor.shift,
            'salary': doctor.salary,
            'patients_assigned': doctor.patients_assigned,
            'available': doctor.available,
            'consultation_fee': float(doctor.consultation_fee),
            'experience': doctor.experience,
            'created_date': doctor.created_date
        }
    
    def nurse_to_dict(self, nurse):
        return {
            'id': nurse.id,
            'name': nurse.name,
            'contact': nurse.contact,
            'address': nurse.address,
            'dob': nurse.dob,
            'gender': nurse.gender,
            'license_no': nurse.license_no,
            'qualification': nurse.qualification,
            'department': nurse.department,
            'shift': nurse.shift,
            'assigned_patients': nurse.assigned_patients,
            'salary': nurse.salary,
            'created_date': nurse.created_date
        }
    
    def department_to_dict(self, department):
        return {
            'id': department.id,
            'name': department.name,
            'description': department.description,
            'head_doctor': department.head_doctor,
            'doctors': department.doctors,
            'nurses': department.nurses,
            'rooms': department.rooms,
            'services': department.services
        }
    
    def room_to_dict(self, room):
        return {
            'number': room.number,
            'room_type': room.room_type,
            'capacity': room.capacity,
            'rate_per_day': float(room.rate_per_day),
            'floor': room.floor,
            'wing': room.wing,
            'available': room.available,
            'current_patients': room.current_patients,
            'nurse_assigned': room.nurse_assigned,
            'amenities': room.amenities
        }
    
    def appointment_to_dict(self, appointment):
        return {
            'id': appointment.id,
            'patient_id': appointment.patient_id,
            'doctor_id': appointment.doctor_id,
            'appointment_date': appointment.appointment_date,
            'purpose': appointment.purpose,
            'priority': appointment.priority,
            'status': appointment.status,
            'notes': appointment.notes,
            'diagnosis': appointment.diagnosis,
            'prescription': appointment.prescription,
            'fee_paid': appointment.fee_paid
        }
    
    def medical_record_to_dict(self, record):
        return {
            'id': record.id,
            'patient_id': record.patient_id,
            'doctor_id': record.doctor_id,
            'date': record.date,
            'diagnosis': record.diagnosis,
            'treatment': record.treatment,
            'medication': record.medication,
            'record_type': record.record_type,
            'vital_signs': record.vital_signs,
            'lab_tests': record.lab_tests,
            'notes': record.notes,
            'follow_up_date': record.follow_up_date
        }
    
    def bill_to_dict(self, bill):
        return {
            'bill_id': bill.bill_id,
            'patient_id': bill.patient_id,
            'bill_date': bill.bill_date,
            'items': bill.items,
            'total_amount': float(bill.total_amount),
            'tax': float(bill.tax),
            'discount': float(bill.discount),
            'final_amount': float(bill.final_amount),
            'payment_status': bill.payment_status,
            'payment_method': bill.payment_method,
            'paid_amount': float(bill.paid_amount),
            'due_date': bill.due_date
        }
    
    def pharmacy_to_dict(self, item):
        return {
            'medicine_id': item.medicine_id,
            'name': item.name,
            'manufacturer': item.manufacturer,
            'price': float(item.price),
            'quantity': item.quantity,
            'expiry_date': item.expiry_date,
            'category': item.category,
            'prescription_required': item.prescription_required,
            'supplier': item.supplier,
            'batch_number': item.batch_number
        }
    
    def lab_test_to_dict(self, test):
        return {
            'test_id': test.test_id,
            'test_name': test.test_name,
            'patient_id': test.patient_id,
            'doctor_id': test.doctor_id,
            'test_date': test.test_date,
            'sample_type': test.sample_type,
            'result': test.result,
            'status': test.status,
            'cost': float(test.cost),
            'normal_range': test.normal_range,
            'technician': test.technician,
            'report_date': test.report_date
        }
    
    def insurance_to_dict(self, insurance):
        return {
            'policy_no': insurance.policy_no,
            'patient_id': insurance.patient_id,
            'provider_name': insurance.provider_name,
            'coverage_amount': float(insurance.coverage_amount),
            'expiry_date': insurance.expiry_date,
            'policy_type': insurance.policy_type,
            'claimed_amount': float(insurance.claimed_amount),
            'premium': float(insurance.premium),
            'deductible': float(insurance.deductible)
        }
    
    def ambulance_to_dict(self, ambulance):
        return {
            'id': ambulance.id,
            'driver_name': ambulance.driver_name,
            'contact': ambulance.contact,
            'vehicle_number': ambulance.vehicle_number,
            'vehicle_type': ambulance.vehicle_type,
            'status': ambulance.status,
            'current_location': ambulance.current_location,
            'last_maintenance': ambulance.last_maintenance,
            'next_maintenance': ambulance.next_maintenance
        }

    # ==================== PATIENT MANAGEMENT ====================
    def add_patient(self, patient_data):
        patient_id = self.storage.get_next_id("patients", "P")
        patient = Patient(
            patient_id, patient_data['name'], patient_data['contact'],
            patient_data['address'], patient_data['dob'], patient_data['gender'],
            patient_data['blood_group'], patient_data['emergency_contact']
        )
        
        if 'allergies' in patient_data:
            patient.allergies = patient_data['allergies']
        if 'current_medications' in patient_data:
            patient.current_medications = patient_data['current_medications']
            
        self.patients[patient_id] = patient
        self.storage.save_data("patients", patient_id, self.patient_to_dict(patient))
        return patient_id
    
    def admit_patient(self, patient_id, doctor_id, room_number, diagnosis, admission_type="Routine"):
        if patient_id in self.patients and room_number in self.rooms:
            patient = self.patients[patient_id]
            room = self.rooms[room_number]
            
            if not room.available:
                return False, "Room is not available"
            
            patient.admission_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            patient.assigned_doctor = doctor_id
            patient.room_number = room_number
            patient.status = "Admitted"
            
            # Create initial medical record
            record_id = self.storage.get_next_id("medical_records", "MR")
            medical_record = MedicalRecord(record_id, patient_id, doctor_id, diagnosis, "", "", admission_type)
            self.medical_records[record_id] = medical_record
            patient.medical_history.append(record_id)
            
            # Update room occupancy
            room.current_patients.append(patient_id)
            if len(room.current_patients) >= room.capacity:
                room.available = False
            
            # Update doctor's patient list
            if doctor_id in self.doctors:
                self.doctors[doctor_id].patients_assigned.append(patient_id)
            
            self.storage.save_data("patients", patient_id, self.patient_to_dict(patient))
            self.storage.save_data("medical_records", record_id, self.medical_record_to_dict(medical_record))
            self.storage.save_data("rooms", room_number, self.room_to_dict(room))
            if doctor_id in self.doctors:
                self.storage.save_data("doctors", doctor_id, self.doctor_to_dict(self.doctors[doctor_id]))
            
            return True, f"Patient admitted successfully. Record ID: {record_id}"
        return False, "Patient or room not found"
    
    def discharge_patient(self, patient_id, discharge_notes=""):
        if patient_id in self.patients:
            patient = self.patients[patient_id]
            
            if patient.status != "Admitted":
                return False, "Patient is not currently admitted"
            
            patient.discharge_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            patient.status = "Discharged"
            
            # Free up the room
            if patient.room_number and patient.room_number in self.rooms:
                room = self.rooms[patient.room_number]
                if patient_id in room.current_patients:
                    room.current_patients.remove(patient_id)
                room.available = True
            
            # Remove from doctor's patient list
            if patient.assigned_doctor and patient.assigned_doctor in self.doctors:
                doctor = self.doctors[patient.assigned_doctor]
                if patient_id in doctor.patients_assigned:
                    doctor.patients_assigned.remove(patient_id)
            
            # Create discharge record
            record_id = self.storage.get_next_id("medical_records", "MR")
            medical_record = MedicalRecord(record_id, patient_id, patient.assigned_doctor, 
                                         "Discharge", discharge_notes, "", "Discharge")
            self.medical_records[record_id] = medical_record
            patient.medical_history.append(record_id)
            
            # Generate final bill
            bill_id = self.generate_bill(patient_id)
            
            self.storage.save_data("patients", patient_id, self.patient_to_dict(patient))
            if patient.room_number:
                self.storage.save_data("rooms", patient.room_number, self.room_to_dict(room))
            if patient.assigned_doctor:
                self.storage.save_data("doctors", patient.assigned_doctor, self.doctor_to_dict(doctor))
            self.storage.save_data("medical_records", record_id, self.medical_record_to_dict(medical_record))
            
            return True, f"Patient discharged successfully. Bill ID: {bill_id}"
        return False, "Patient not found"
    
    def generate_bill(self, patient_id):
        if patient_id not in self.patients:
            return None
            
        patient = self.patients[patient_id]
        bill_id = self.storage.get_next_id("bills", "B")
        bill = Billing(bill_id, patient_id, datetime.now().strftime("%Y-%m-%d"))
        
        # Calculate room charges
        room_charge = Decimal('0.00')
        if patient.room_number and patient.room_number in self.rooms:
            room = self.rooms[patient.room_number]
            if patient.admission_date and patient.discharge_date:
                admission_date = datetime.strptime(patient.admission_date, "%Y-%m-%d %H:%M:%S")
                discharge_date = datetime.strptime(patient.discharge_date, "%Y-%m-%d %H:%M:%S")
                days_stayed = (discharge_date - admission_date).days
                if days_stayed == 0:
                    days_stayed = 1
                room_charge = Decimal(str(room.rate_per_day)) * Decimal(str(days_stayed))
            else:
                room_charge = Decimal(str(room.rate_per_day))
            
            bill.items.append({
                "description": f"Room Charges ({room.room_type}) - {days_stayed if patient.discharge_date else 1} days",
                "amount": float(room_charge),
                "quantity": 1
            })
        
        # Calculate doctor fees
        doctor_fee = Decimal('0.00')
        if patient.assigned_doctor and patient.assigned_doctor in self.doctors:
            doctor = self.doctors[patient.assigned_doctor]
            doctor_fee = doctor.consultation_fee
            bill.items.append({
                "description": f"Doctor Consultation - Dr. {doctor.name}",
                "amount": float(doctor_fee),
                "quantity": 1
            })
        
        # Calculate medicine charges from medical records
        medicine_charge = Decimal('0.00')
        for record_id in patient.medical_history:
            if record_id in self.medical_records:
                record = self.medical_records[record_id]
                for med in record.medication:
                    if isinstance(med, dict) and 'medicine_id' in med:
                        med_id = med['medicine_id']
                        if med_id in self.pharmacy_items:
                            medicine = self.pharmacy_items[med_id]
                            qty = med.get('quantity', 1)
                            cost = medicine.price * Decimal(str(qty))
                            medicine_charge += cost
                            bill.items.append({
                                "description": f"Medicine - {medicine.name}",
                                "amount": float(cost),
                                "quantity": qty
                            })
        
        # Calculate lab test charges
        test_charge = Decimal('0.00')
        for record_id in patient.medical_history:
            if record_id in self.medical_records:
                record = self.medical_records[record_id]
                for test_id in record.lab_tests:
                    if test_id in self.lab_tests:
                        test = self.lab_tests[test_id]
                        test_charge += test.cost
                        bill.items.append({
                            "description": f"Lab Test - {test.test_name}",
                            "amount": float(test.cost),
                            "quantity": 1
                        })
        
        # Calculate other services
        other_charges = Decimal('0.00')
        if patient.room_number and 'ICU' in patient.room_number:
            other_charges += Decimal('1000.00')  # ICU additional charges
            bill.items.append({
                "description": "ICU Additional Charges",
                "amount": 1000.00,
                "quantity": 1
            })
        
        subtotal = room_charge + doctor_fee + medicine_charge + test_charge + other_charges
        tax = subtotal * Decimal('0.18')  # 18% GST
        total_amount = subtotal + tax
        
        bill.total_amount = subtotal
        bill.tax = tax
        bill.final_amount = total_amount
        bill.due_date = (datetime.now() + timedelta(days=15)).strftime("%Y-%m-%d")
        
        self.bills[bill_id] = bill
        patient.bills.append(bill_id)
        
        self.storage.save_data("bills", bill_id, self.bill_to_dict(bill))
        self.storage.save_data("patients", patient_id, self.patient_to_dict(patient))
        
        return bill_id
    
    def add_medical_record(self, patient_id, doctor_id, diagnosis, treatment, medication, record_type="Consultation"):
        if patient_id in self.patients:
            record_id = self.storage.get_next_id("medical_records", "MR")
            medical_record = MedicalRecord(record_id, patient_id, doctor_id, diagnosis, treatment, medication, record_type)
            self.medical_records[record_id] = medical_record
            
            patient = self.patients[patient_id]
            patient.medical_history.append(record_id)
            
            self.storage.save_data("medical_records", record_id, self.medical_record_to_dict(medical_record))
            self.storage.save_data("patients", patient_id, self.patient_to_dict(patient))
            
            return record_id
        return None
    
    def schedule_appointment(self, patient_id, doctor_id, appointment_date, purpose, priority="Normal"):
        if patient_id in self.patients and doctor_id in self.doctors:
            appointment_id = self.storage.get_next_id("appointments", "APP")
            appointment = Appointment(appointment_id, patient_id, doctor_id, appointment_date, purpose, priority)
            self.appointments[appointment_id] = appointment
            
            self.storage.save_data("appointments", appointment_id, self.appointment_to_dict(appointment))
            return appointment_id
        return None
    
    def prescribe_medicine(self, patient_id, doctor_id, medicine_id, quantity, dosage, duration):
        if (patient_id in self.patients and doctor_id in self.doctors and 
            medicine_id in self.pharmacy_items):
            
            medicine = self.pharmacy_items[medicine_id]
            if medicine.quantity < quantity:
                return False, "Insufficient stock"
            
            # Reduce stock
            medicine.quantity -= quantity
            
            # Add to medical record
            prescription = {
                "medicine_id": medicine_id,
                "name": medicine.name,
                "quantity": quantity,
                "dosage": dosage,
                "duration": duration,
                "price": float(medicine.price),
                "total_cost": float(medicine.price * Decimal(str(quantity)))
            }
            
            record_id = self.add_medical_record(
                patient_id, doctor_id, 
                f"Prescription for {medicine.name}",
                f"Dosage: {dosage}, Duration: {duration}",
                [prescription],
                "Prescription"
            )
            
            self.storage.save_data("pharmacy", medicine_id, self.pharmacy_to_dict(medicine))
            
            return True, f"Medicine prescribed. Record ID: {record_id}"
        return False, "Invalid patient, doctor or medicine"
    
    def order_lab_test(self, patient_id, doctor_id, test_name, sample_type):
        if patient_id in self.patients and doctor_id in self.doctors:
            test_id = self.storage.get_next_id("lab_tests", "LT")
            
            # Get test cost from catalog
            test_cost = Decimal('0.00')
            for test_key, test_info in self.lab_tests_catalog.items():
                if test_info["name"] == test_name:
                    test_cost = Decimal(str(test_info["cost"]))
                    break
            
            lab_test = LabTest(test_id, test_name, patient_id, doctor_id, 
                             datetime.now().strftime("%Y-%m-%d"), sample_type)
            lab_test.cost = test_cost
            self.lab_tests[test_id] = lab_test
            
            # Add to medical record
            record_id = self.add_medical_record(
                patient_id, doctor_id,
                f"Lab Test Ordered: {test_name}",
                f"Sample Type: {sample_type}",
                [],
                "Lab Test"
            )
            
            if record_id and record_id in self.medical_records:
                self.medical_records[record_id].lab_tests.append(test_id)
                self.storage.save_data("medical_records", record_id, self.medical_record_to_dict(self.medical_records[record_id]))
            
            self.storage.save_data("lab_tests", test_id, self.lab_test_to_dict(lab_test))
            
            return test_id
        return None
    
    def get_patient_report(self, patient_id):
        if patient_id not in self.patients:
            return None
            
        patient = self.patients[patient_id]
        report = {
            'patient_info': self.patient_to_dict(patient),
            'medical_history': [],
            'bills': [],
            'appointments': []
        }
        
        # Get medical records
        for record_id in patient.medical_history:
            if record_id in self.medical_records:
                report['medical_history'].append(self.medical_record_to_dict(self.medical_records[record_id]))
        
        # Get bills
        for bill_id in patient.bills:
            if bill_id in self.bills:
                report['bills'].append(self.bill_to_dict(self.bills[bill_id]))
        
        # Get appointments
        for appointment_id, appointment in self.appointments.items():
            if appointment.patient_id == patient_id:
                report['appointments'].append(self.appointment_to_dict(appointment))
        
        return report

# ==================== TKINTER GUI ====================
class HospitalGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Hospital Management System")
        self.root.geometry("1400x800")
        # Maximise the window. 'zoomed' only exists on Windows (and macOS Aqua); Linux uses the
        # '-zoomed' attribute. Calling state('zoomed') there crashed the app at start-up.
        try:
            self.root.state('zoomed')
        except tk.TclError:
            try:
                self.root.attributes('-zoomed', True)
            except tk.TclError:
                pass  # leave the default window size
        
        # Configure styles
        self.style = ttk.Style()
        self.style.configure('TFrame', background='#f0f8ff')
        self.style.configure('TLabel', background='#f0f8ff', font=('Arial', 10))
        self.style.configure('TButton', font=('Arial', 10))
        self.style.configure('Header.TLabel', font=('Arial', 16, 'bold'))
        self.style.configure('Title.TLabel', font=('Arial', 20, 'bold'))
        
        self.hospital = HospitalManagementSystem()
        
        self.create_main_interface()
    
    def create_main_interface(self):
        # Create main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill='x', pady=(0, 20))
        
        ttk.Label(header_frame, text="🏥 Advanced Hospital Management System", 
                 style='Title.TLabel', foreground='#2E86AB').pack(pady=10)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill='both', expand=True)
        
        # Create all tabs
        self.create_dashboard_tab()
        self.create_patient_tab()
        self.create_doctor_tab()
        self.create_appointment_tab()
        self.create_billing_tab()
        self.create_pharmacy_tab()
        self.create_lab_tab()
        self.create_room_tab()
        self.create_reports_tab()
        self.create_analytics_tab()
    
    def create_dashboard_tab(self):
        dashboard_tab = ttk.Frame(self.notebook)
        self.notebook.add(dashboard_tab, text='📊 Dashboard')
        
        # Stats frame
        stats_frame = ttk.LabelFrame(dashboard_tab, text="Hospital Statistics", padding=15)
        stats_frame.pack(fill='x', padx=10, pady=10)
        
        stats_data = [
            ("Total Patients", len(self.hospital.patients)),
            ("Active Doctors", len(self.hospital.doctors)),
            ("Available Rooms", sum(1 for room in self.hospital.rooms.values() if room.available)),
            ("Today's Appointments", self.get_todays_appointments_count()),
            ("Pending Bills", sum(1 for bill in self.hospital.bills.values() if bill.payment_status == "Pending")),
            ("Pharmacy Stock", sum(item.quantity for item in self.hospital.pharmacy_items.values()))
        ]
        
        for i, (label, value) in enumerate(stats_data):
            frame = ttk.Frame(stats_frame, relief='raised', padding=10)
            frame.grid(row=0, column=i, padx=5, sticky='ew')
            ttk.Label(frame, text=label, font=('Arial', 12)).pack()
            ttk.Label(frame, text=str(value), font=('Arial', 24, 'bold'), 
                     foreground='#2E86AB').pack()
        
        # Quick actions
        actions_frame = ttk.LabelFrame(dashboard_tab, text="Quick Actions", padding=15)
        actions_frame.pack(fill='x', padx=10, pady=10)
        
        actions = [
            ("👥 Register Patient", self.show_patient_tab),
            ("🩺 Book Appointment", self.show_appointment_tab),
            ("💊 Pharmacy", self.show_pharmacy_tab),
            ("🧪 Lab Tests", self.show_lab_tab),
            ("💰 Generate Bill", self.show_billing_tab),
            ("📋 Reports", self.show_reports_tab)
        ]
        
        for i, (text, command) in enumerate(actions):
            btn = ttk.Button(actions_frame, text=text, command=command)
            btn.grid(row=0, column=i, padx=5, sticky='ew')
        
        # Recent activities
        activities_frame = ttk.LabelFrame(dashboard_tab, text="Recent Activities", padding=15)
        activities_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.activities_text = scrolledtext.ScrolledText(activities_frame, height=15, width=100, font=('Arial', 10))
        self.activities_text.pack(fill='both', expand=True)
        
        self.update_recent_activities()
    
    def get_todays_appointments_count(self):
        today = datetime.now().strftime("%Y-%m-%d")
        count = 0
        for appointment in self.hospital.appointments.values():
            if appointment.appointment_date.startswith(today) and appointment.status == "Scheduled":
                count += 1
        return count
    
    def update_recent_activities(self):
        self.activities_text.delete(1.0, tk.END)
        
        # Get recent patients
        patients = list(self.hospital.patients.values())[-5:]
        for patient in reversed(patients):
            self.activities_text.insert(tk.END, f"📅 {patient.created_date} - Patient Registered: {patient.name} ({patient.id})\n")
        
        # Get recent appointments
        appointments = list(self.hospital.appointments.values())[-3:]
        for appointment in reversed(appointments):
            if appointment.patient_id in self.hospital.patients:
                patient_name = self.hospital.patients[appointment.patient_id].name
                self.activities_text.insert(tk.END, f"📅 {appointment.appointment_date} - Appointment: {patient_name}\n")
        
        self.activities_text.config(state=tk.DISABLED)
    
    def create_patient_tab(self):
        patient_tab = ttk.Frame(self.notebook)
        self.notebook.add(patient_tab, text='👥 Patients')
        
        # Main frame with paned window
        paned_window = ttk.PanedWindow(patient_tab, orient=tk.HORIZONTAL)
        paned_window.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Left frame - Registration
        left_frame = ttk.LabelFrame(paned_window, text="Patient Registration", padding=10)
        paned_window.add(left_frame, weight=1)
        
        # Registration form
        form_frame = ttk.Frame(left_frame)
        form_frame.pack(fill='both', expand=True)
        
        fields = [
            ("Name *", "p_name"),
            ("Contact *", "p_contact"),
            ("Address *", "p_address"),
            ("Date of Birth (YYYY-MM-DD) *", "p_dob"),
            ("Gender *", "p_gender"),
            ("Blood Group *", "p_blood"),
            ("Emergency Contact *", "p_emergency_contact"),
            ("Allergies", "p_allergies"),
            ("Current Medications", "p_medications")
        ]
        
        self.patient_vars = {}
        for i, (label, var_name) in enumerate(fields):
            ttk.Label(form_frame, text=label).grid(row=i, column=0, sticky='w', pady=5)
            if "Gender" in label:
                gender_var = tk.StringVar()
                gender_combo = ttk.Combobox(form_frame, textvariable=gender_var, values=["Male", "Female", "Other"])
                gender_combo.grid(row=i, column=1, sticky='ew', pady=5, padx=5)
                self.patient_vars[var_name] = gender_var
            else:
                entry = ttk.Entry(form_frame, width=30)
                entry.grid(row=i, column=1, sticky='ew', pady=5, padx=5)
                self.patient_vars[var_name] = entry
        
        # Buttons
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="Register Patient", 
                  command=self.register_patient).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Admit Patient", 
                  command=self.admit_patient_dialog).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Discharge Patient", 
                  command=self.discharge_patient_dialog).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Medical Records", 
                  command=self.medical_records_dialog).pack(side='left', padx=5)
        
        # Right frame - Patient list
        right_frame = ttk.LabelFrame(paned_window, text="Patient Records", padding=10)
        paned_window.add(right_frame, weight=2)
        
        # Search frame
        search_frame = ttk.Frame(right_frame)
        search_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(search_frame, text="Search:").pack(side='left', padx=5)
        self.patient_search = ttk.Entry(search_frame, width=30)
        self.patient_search.pack(side='left', padx=5)
        ttk.Button(search_frame, text="Search", 
                  command=self.search_patients).pack(side='left', padx=5)
        ttk.Button(search_frame, text="Refresh", 
                  command=self.refresh_patient_list).pack(side='left', padx=5)
        
        # Patient list
        list_frame = ttk.Frame(right_frame)
        list_frame.pack(fill='both', expand=True)
        
        columns = ('ID', 'Name', 'Contact', 'Status', 'Room', 'Doctor', 'Admission Date')
        self.patient_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.patient_tree.heading(col, text=col)
            self.patient_tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.patient_tree.yview)
        self.patient_tree.configure(yscrollcommand=scrollbar.set)
        
        self.patient_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Double click to view details
        self.patient_tree.bind('<Double-1>', self.view_patient_details)
        
        self.refresh_patient_list()
    
    def create_doctor_tab(self):
        doctor_tab = ttk.Frame(self.notebook)
        self.notebook.add(doctor_tab, text='🩺 Doctors')
        
        # Doctor list frame
        list_frame = ttk.LabelFrame(doctor_tab, text="Available Doctors", padding=10)
        list_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Search frame
        search_frame = ttk.Frame(list_frame)
        search_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(search_frame, text="Specialization:").pack(side='left', padx=5)
        self.doctor_specialization = ttk.Combobox(search_frame, values=list(set(doc.specialization for doc in self.hospital.doctors.values())))
        self.doctor_specialization.pack(side='left', padx=5)
        ttk.Button(search_frame, text="Filter", 
                  command=self.filter_doctors).pack(side='left', padx=5)
        ttk.Button(search_frame, text="Show All", 
                  command=self.refresh_doctor_list).pack(side='left', padx=5)
        
        columns = ('ID', 'Name', 'Specialization', 'Contact', 'Department', 'Available', 'Fee')
        self.doctor_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.doctor_tree.heading(col, text=col)
            self.doctor_tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.doctor_tree.yview)
        self.doctor_tree.configure(yscrollcommand=scrollbar.set)
        
        self.doctor_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.refresh_doctor_list()
    
    def create_appointment_tab(self):
        appointment_tab = ttk.Frame(self.notebook)
        self.notebook.add(appointment_tab, text='📅 Appointments')
        
        # Main frame with paned window
        paned_window = ttk.PanedWindow(appointment_tab, orient=tk.HORIZONTAL)
        paned_window.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Left frame - Booking
        left_frame = ttk.LabelFrame(paned_window, text="Book Appointment", padding=10)
        paned_window.add(left_frame, weight=1)
        
        # Booking form
        form_frame = ttk.Frame(left_frame)
        form_frame.pack(fill='both', expand=True)
        
        ttk.Label(form_frame, text="Patient ID:").grid(row=0, column=0, sticky='w', pady=5)
        self.app_patient_id = ttk.Combobox(form_frame, values=list(self.hospital.patients.keys()))
        self.app_patient_id.grid(row=0, column=1, sticky='ew', pady=5, padx=5)
        
        ttk.Label(form_frame, text="Doctor:").grid(row=1, column=0, sticky='w', pady=5)
        self.app_doctor = ttk.Combobox(form_frame, values=list(self.hospital.doctors.keys()))
        self.app_doctor.grid(row=1, column=1, sticky='ew', pady=5, padx=5)
        
        ttk.Label(form_frame, text="Date (YYYY-MM-DD):").grid(row=2, column=0, sticky='w', pady=5)
        self.app_date = ttk.Entry(form_frame)
        self.app_date.grid(row=2, column=1, sticky='ew', pady=5, padx=5)
        self.app_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        ttk.Label(form_frame, text="Time (HH:MM):").grid(row=3, column=0, sticky='w', pady=5)
        self.app_time = ttk.Entry(form_frame)
        self.app_time.grid(row=3, column=1, sticky='ew', pady=5, padx=5)
        self.app_time.insert(0, "10:00")
        
        ttk.Label(form_frame, text="Purpose:").grid(row=4, column=0, sticky='w', pady=5)
        self.app_purpose = ttk.Entry(form_frame)
        self.app_purpose.grid(row=4, column=1, sticky='ew', pady=5, padx=5)
        
        ttk.Label(form_frame, text="Priority:").grid(row=5, column=0, sticky='w', pady=5)
        self.app_priority = ttk.Combobox(form_frame, values=["Normal", "High", "Emergency"])
        self.app_priority.set("Normal")
        self.app_priority.grid(row=5, column=1, sticky='ew', pady=5, padx=5)
        
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="Book Appointment", 
                  command=self.book_appointment).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Clear Form", 
                  command=self.clear_appointment_form).pack(side='left', padx=5)
        
        # Right frame - Appointments list
        right_frame = ttk.LabelFrame(paned_window, text="Scheduled Appointments", padding=10)
        paned_window.add(right_frame, weight=2)
        
        columns = ('ID', 'Patient', 'Doctor', 'Date', 'Purpose', 'Status', 'Priority')
        self.appointment_tree = ttk.Treeview(right_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.appointment_tree.heading(col, text=col)
            self.appointment_tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(right_frame, orient='vertical', command=self.appointment_tree.yview)
        self.appointment_tree.configure(yscrollcommand=scrollbar.set)
        
        self.appointment_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Context menu for appointments
        self.appointment_menu = tk.Menu(self.root, tearoff=0)
        self.appointment_menu.add_command(label="Mark Completed", command=self.mark_appointment_completed)
        self.appointment_menu.add_command(label="Cancel Appointment", command=self.cancel_appointment)
        self.appointment_tree.bind("<Button-3>", self.show_appointment_menu)
        
        self.refresh_appointment_list()
    
    def create_billing_tab(self):
        billing_tab = ttk.Frame(self.notebook)
        self.notebook.add(billing_tab, text='💰 Billing')
        
        # Main frame with paned window
        paned_window = ttk.PanedWindow(billing_tab, orient=tk.HORIZONTAL)
        paned_window.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Left frame - Bill generation
        left_frame = ttk.LabelFrame(paned_window, text="Bill Management", padding=10)
        paned_window.add(left_frame, weight=1)
        
        form_frame = ttk.Frame(left_frame)
        form_frame.pack(fill='both', expand=True)
        
        ttk.Label(form_frame, text="Patient ID:").grid(row=0, column=0, sticky='w', pady=5)
        self.bill_patient_id = ttk.Combobox(form_frame, values=list(self.hospital.patients.keys()))
        self.bill_patient_id.grid(row=0, column=1, sticky='ew', pady=5, padx=5)
        self.bill_patient_id.bind('<<ComboboxSelected>>', self.load_patient_bills)
        
        ttk.Label(form_frame, text="Bill Type:").grid(row=1, column=0, sticky='w', pady=5)
        self.bill_type = ttk.Combobox(form_frame, values=["Admission", "Consultation", "Procedure", "Pharmacy", "Lab Test", "Final"])
        self.bill_type.grid(row=1, column=1, sticky='ew', pady=5, padx=5)
        
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="Generate Bill", 
                  command=self.generate_bill_gui).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Add Service", 
                  command=self.add_service_dialog).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="Mark Paid", 
                  command=self.mark_bill_paid).pack(side='left', padx=5)
        
        # Bills list for patient
        bills_frame = ttk.LabelFrame(form_frame, text="Patient Bills")
        bills_frame.grid(row=3, column=0, columnspan=2, sticky='ew', pady=10)
        
        columns = ('Bill ID', 'Date', 'Amount', 'Status')
        self.bills_tree = ttk.Treeview(bills_frame, columns=columns, show='headings', height=8)
        
        for col in columns:
            self.bills_tree.heading(col, text=col)
            self.bills_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(bills_frame, orient='vertical', command=self.bills_tree.yview)
        self.bills_tree.configure(yscrollcommand=scrollbar.set)
        
        self.bills_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.bills_tree.bind('<Double-1>', self.view_bill_details)
        
        # Right frame - Bill details
        right_frame = ttk.LabelFrame(paned_window, text="Bill Details", padding=10)
        paned_window.add(right_frame, weight=2)
        
        self.bill_text = scrolledtext.ScrolledText(right_frame, height=25, width=80, font=('Courier', 10))
        self.bill_text.pack(fill='both', expand=True)
    
    def create_pharmacy_tab(self):
        pharmacy_tab = ttk.Frame(self.notebook)
        self.notebook.add(pharmacy_tab, text='💊 Pharmacy')
        
        # Main frame with paned window
        paned_window = ttk.PanedWindow(pharmacy_tab, orient=tk.HORIZONTAL)
        paned_window.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Left frame - Medicine management
        left_frame = ttk.LabelFrame(paned_window, text="Medicine Management", padding=10)
        paned_window.add(left_frame, weight=1)
        
        # Medicine list
        list_frame = ttk.Frame(left_frame)
        list_frame.pack(fill='both', expand=True)
        
        columns = ('ID', 'Name', 'Price', 'Quantity', 'Category', 'Expiry')
        self.pharmacy_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.pharmacy_tree.heading(col, text=col)
            self.pharmacy_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.pharmacy_tree.yview)
        self.pharmacy_tree.configure(yscrollcommand=scrollbar.set)
        
        self.pharmacy_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Medicine actions
        action_frame = ttk.Frame(left_frame)
        action_frame.pack(fill='x', pady=10)
        
        ttk.Button(action_frame, text="Add Medicine", 
                  command=self.add_medicine_dialog).pack(side='left', padx=5)
        ttk.Button(action_frame, text="Update Stock", 
                  command=self.update_stock_dialog).pack(side='left', padx=5)
        ttk.Button(action_frame, text="Prescribe", 
                  command=self.prescribe_medicine_dialog).pack(side='left', padx=5)
        
        # Right frame - Prescription
        right_frame = ttk.LabelFrame(paned_window, text="Prescription Management", padding=10)
        paned_window.add(right_frame, weight=1)
        
        ttk.Label(right_frame, text="Patient ID:").pack(anchor='w', pady=2)
        self.presc_patient_id = ttk.Combobox(right_frame, values=list(self.hospital.patients.keys()))
        self.presc_patient_id.pack(fill='x', pady=2)
        
        ttk.Label(right_frame, text="Doctor ID:").pack(anchor='w', pady=2)
        self.presc_doctor_id = ttk.Combobox(right_frame, values=list(self.hospital.doctors.keys()))
        self.presc_doctor_id.pack(fill='x', pady=2)
        
        self.prescription_text = scrolledtext.ScrolledText(right_frame, height=15, width=40)
        self.prescription_text.pack(fill='both', expand=True, pady=10)
        
        ttk.Button(right_frame, text="Save Prescription", 
                  command=self.save_prescription).pack(pady=5)
        
        self.refresh_pharmacy_list()
    
    def create_lab_tab(self):
        lab_tab = ttk.Frame(self.notebook)
        self.notebook.add(lab_tab, text='🧪 Laboratory')
        
        # Main frame with paned window
        paned_window = ttk.PanedWindow(lab_tab, orient=tk.HORIZONTAL)
        paned_window.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Left frame - Test management
        left_frame = ttk.LabelFrame(paned_window, text="Lab Test Management", padding=10)
        paned_window.add(left_frame, weight=1)
        
        # Available tests
        tests_frame = ttk.LabelFrame(left_frame, text="Available Tests")
        tests_frame.pack(fill='both', expand=True, pady=5)
        
        self.tests_listbox = tk.Listbox(tests_frame, height=10)
        for test_key, test_info in self.hospital.lab_tests_catalog.items():
            self.tests_listbox.insert(tk.END, f"{test_info['name']} - ₹{test_info['cost']}")
        self.tests_listbox.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Test ordering
        order_frame = ttk.Frame(left_frame)
        order_frame.pack(fill='x', pady=10)
        
        ttk.Label(order_frame, text="Patient ID:").pack(side='left', padx=2)
        self.lab_patient_id = ttk.Combobox(order_frame, values=list(self.hospital.patients.keys()), width=15)
        self.lab_patient_id.pack(side='left', padx=2)
        
        ttk.Label(order_frame, text="Doctor ID:").pack(side='left', padx=2)
        self.lab_doctor_id = ttk.Combobox(order_frame, values=list(self.hospital.doctors.keys()), width=15)
        self.lab_doctor_id.pack(side='left', padx=2)
        
        ttk.Button(order_frame, text="Order Test", 
                  command=self.order_lab_test_gui).pack(side='left', padx=5)
        
        # Right frame - Test results
        right_frame = ttk.LabelFrame(paned_window, text="Test Results & Management", padding=10)
        paned_window.add(right_frame, weight=2)
        
        # Test orders list
        orders_frame = ttk.Frame(right_frame)
        orders_frame.pack(fill='x', pady=5)
        
        columns = ('Test ID', 'Patient', 'Test Name', 'Status', 'Result')
        self.lab_tests_tree = ttk.Treeview(orders_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            self.lab_tests_tree.heading(col, text=col)
            self.lab_tests_tree.column(col, width=120)
        
        scrollbar = ttk.Scrollbar(orders_frame, orient='vertical', command=self.lab_tests_tree.yview)
        self.lab_tests_tree.configure(yscrollcommand=scrollbar.set)
        
        self.lab_tests_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Test result frame
        result_frame = ttk.LabelFrame(right_frame, text="Test Result")
        result_frame.pack(fill='both', expand=True, pady=5)
        
        self.lab_result_text = scrolledtext.ScrolledText(result_frame, height=8, width=80)
        self.lab_result_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        action_frame = ttk.Frame(result_frame)
        action_frame.pack(fill='x', pady=5)
        
        ttk.Button(action_frame, text="Update Result", 
                  command=self.update_lab_result).pack(side='left', padx=5)
        ttk.Button(action_frame, text="Mark Complete", 
                  command=self.mark_test_complete).pack(side='left', padx=5)
        
        self.lab_tests_tree.bind('<<TreeviewSelect>>', self.load_lab_test_details)
        self.refresh_lab_tests_list()
    
    def create_room_tab(self):
        room_tab = ttk.Frame(self.notebook)
        self.notebook.add(room_tab, text='🏥 Rooms')
        
        # Rooms management frame
        rooms_frame = ttk.LabelFrame(room_tab, text="Room Management", padding=10)
        rooms_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Filter frame
        filter_frame = ttk.Frame(rooms_frame)
        filter_frame.pack(fill='x', pady=(0, 10))
        
        ttk.Label(filter_frame, text="Room Type:").pack(side='left', padx=5)
        self.room_type_filter = ttk.Combobox(filter_frame, values=["All", "General", "ICU", "Private", "Semi-Private", "Emergency"])
        self.room_type_filter.set("All")
        self.room_type_filter.pack(side='left', padx=5)
        
        ttk.Label(filter_frame, text="Status:").pack(side='left', padx=5)
        self.room_status_filter = ttk.Combobox(filter_frame, values=["All", "Available", "Occupied"])
        self.room_status_filter.set("All")
        self.room_status_filter.pack(side='left', padx=5)
        
        ttk.Button(filter_frame, text="Apply Filter", 
                  command=self.filter_rooms).pack(side='left', padx=5)
        ttk.Button(filter_frame, text="Show All", 
                  command=self.refresh_room_list).pack(side='left', padx=5)
        
        # Rooms list
        list_frame = ttk.Frame(rooms_frame)
        list_frame.pack(fill='both', expand=True)
        
        columns = ('Room No', 'Type', 'Floor', 'Wing', 'Rate/Day', 'Status', 'Patients', 'Nurse')
        self.room_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=20)
        
        for col in columns:
            self.room_tree.heading(col, text=col)
            self.room_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(list_frame, orient='vertical', command=self.room_tree.yview)
        self.room_tree.configure(yscrollcommand=scrollbar.set)
        
        self.room_tree.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        self.refresh_room_list()
    
    def create_reports_tab(self):
        reports_tab = ttk.Frame(self.notebook)
        self.notebook.add(reports_tab, text='📋 Reports')
        
        # Report generation frame
        report_frame = ttk.LabelFrame(reports_tab, text="Generate Reports", padding=10)
        report_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Label(report_frame, text="Report Type:").pack(side='left', padx=5)
        self.report_type = ttk.Combobox(report_frame, values=[
            "Patient Admission Report", "Billing Report", "Doctor Performance Report", 
            "Room Utilization Report", "Pharmacy Stock Report", "Lab Tests Report",
            "Financial Summary", "Patient Discharge Summary"
        ], state="readonly", width=25)
        self.report_type.set("Patient Admission Report")
        self.report_type.pack(side='left', padx=5)
        
        ttk.Label(report_frame, text="Date From:").pack(side='left', padx=5)
        self.report_date_from = ttk.Entry(report_frame, width=12)
        self.report_date_from.pack(side='left', padx=5)
        self.report_date_from.insert(0, datetime.now().strftime("%Y-%m-01"))
        
        ttk.Label(report_frame, text="Date To:").pack(side='left', padx=5)
        self.report_date_to = ttk.Entry(report_frame, width=12)
        self.report_date_to.pack(side='left', padx=5)
        self.report_date_to.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        ttk.Button(report_frame, text="Generate Report", 
                  command=self.generate_report).pack(side='left', padx=5)
        ttk.Button(report_frame, text="Export to CSV", 
                  command=self.export_report).pack(side='left', padx=5)
        ttk.Button(report_frame, text="Print Report", 
                  command=self.print_report).pack(side='left', padx=5)
        
        # Report display
        display_frame = ttk.LabelFrame(reports_tab, text="Report Output", padding=10)
        display_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.report_text = scrolledtext.ScrolledText(display_frame, height=25, width=100, font=('Courier', 9))
        self.report_text.pack(fill='both', expand=True)
    
    def create_analytics_tab(self):
        analytics_tab = ttk.Frame(self.notebook)
        self.notebook.add(analytics_tab, text='📈 Analytics')
        
        # Analytics content
        content_frame = ttk.Frame(analytics_tab)
        content_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Analytics buttons
        analytics_frame = ttk.LabelFrame(content_frame, text="Hospital Analytics", padding=15)
        analytics_frame.pack(fill='x', pady=10)
        
        analytics_buttons = [
            ("📊 Patient Statistics", self.show_patient_stats),
            ("💰 Revenue Analytics", self.show_revenue_analytics),
            ("🩺 Doctor Performance", self.show_doctor_performance),
            ("🏥 Room Utilization", self.show_room_utilization),
            ("💊 Pharmacy Analytics", self.show_pharmacy_analytics),
            ("📅 Appointment Analytics", self.show_appointment_analytics)
        ]
        
        for i, (text, command) in enumerate(analytics_buttons):
            btn = ttk.Button(analytics_frame, text=text, command=command)
            btn.grid(row=i//3, column=i%3, padx=5, pady=5, sticky='ew')
        
        # Analytics display
        display_frame = ttk.LabelFrame(content_frame, text="Analytics Dashboard", padding=10)
        display_frame.pack(fill='both', expand=True, pady=10)
        
        self.analytics_text = scrolledtext.ScrolledText(display_frame, height=20, width=100, font=('Arial', 10))
        self.analytics_text.pack(fill='both', expand=True)

    # ==================== GUI METHODS ====================
    
    # Patient Management Methods
    def register_patient(self):
        try:
            # Validate required fields
            required_fields = ['p_name', 'p_contact', 'p_address', 'p_dob', 'p_gender', 'p_blood', 'p_emergency_contact']
            for field in required_fields:
                value = self.patient_vars[field].get() if hasattr(self.patient_vars[field], 'get') else self.patient_vars[field]
                if not value:
                    messagebox.showerror("Error", f"Please fill all required fields")
                    return
            
            patient_data = {
                'name': self.patient_vars['p_name'].get(),
                'contact': self.patient_vars['p_contact'].get(),
                'address': self.patient_vars['p_address'].get(),
                'dob': self.patient_vars['p_dob'].get(),
                'gender': self.patient_vars['p_gender'].get(),
                'blood_group': self.patient_vars['p_blood'].get(),
                'emergency_contact': self.patient_vars['p_emergency_contact'].get(),
                'allergies': self.patient_vars['p_allergies'].get().split(',') if self.patient_vars['p_allergies'].get() else [],
                'current_medications': self.patient_vars['p_medications'].get().split(',') if self.patient_vars['p_medications'].get() else []
            }
            
            patient_id = self.hospital.add_patient(patient_data)
            messagebox.showinfo("Success", f"Patient registered successfully!\nPatient ID: {patient_id}")
            
            # Clear form
            for widget in self.patient_vars.values():
                if hasattr(widget, 'delete'):
                    widget.delete(0, tk.END)
                elif hasattr(widget, 'set'):
                    widget.set('')
            
            self.refresh_patient_list()
            self.update_recent_activities()
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to register patient: {str(e)}")
    
    def admit_patient_dialog(self):
        admit_window = tk.Toplevel(self.root)
        admit_window.title("Admit Patient")
        admit_window.geometry("500x400")
        admit_window.transient(self.root)
        admit_window.grab_set()
        
        ttk.Label(admit_window, text="Patient ID:").pack(anchor='w', pady=5)
        patient_combo = ttk.Combobox(admit_window, values=list(self.hospital.patients.keys()))
        patient_combo.pack(fill='x', pady=5, padx=10)
        
        ttk.Label(admit_window, text="Assign Doctor:").pack(anchor='w', pady=5)
        doctor_combo = ttk.Combobox(admit_window, values=list(self.hospital.doctors.keys()))
        doctor_combo.pack(fill='x', pady=5, padx=10)
        
        ttk.Label(admit_window, text="Room Number:").pack(anchor='w', pady=5)
        available_rooms = [room for room in self.hospital.rooms.values() if room.available]
        room_combo = ttk.Combobox(admit_window, values=[room.number for room in available_rooms])
        room_combo.pack(fill='x', pady=5, padx=10)
        
        ttk.Label(admit_window, text="Initial Diagnosis:").pack(anchor='w', pady=5)
        diagnosis_entry = scrolledtext.ScrolledText(admit_window, height=4, width=50)
        diagnosis_entry.pack(fill='x', pady=5, padx=10)
        
        ttk.Label(admit_window, text="Admission Type:").pack(anchor='w', pady=5)
        admission_type = ttk.Combobox(admit_window, values=["Routine", "Emergency", "Surgery", "Observation"])
        admission_type.set("Routine")
        admission_type.pack(fill='x', pady=5, padx=10)
        
        def admit():
            try:
                patient_id = patient_combo.get()
                doctor_id = doctor_combo.get()
                room_number = room_combo.get()
                diagnosis = diagnosis_entry.get(1.0, tk.END).strip()
                adm_type = admission_type.get()
                
                if not all([patient_id, doctor_id, room_number, diagnosis]):
                    messagebox.showerror("Error", "Please fill all fields")
                    return
                
                success, message = self.hospital.admit_patient(patient_id, doctor_id, room_number, diagnosis, adm_type)
                if success:
                    messagebox.showinfo("Success", message)
                    admit_window.destroy()
                    self.refresh_patient_list()
                    self.update_recent_activities()
                else:
                    messagebox.showerror("Error", message)
            except Exception as e:
                messagebox.showerror("Error", f"Admission failed: {str(e)}")
        
        ttk.Button(admit_window, text="Admit Patient", command=admit).pack(pady=10)
    
    def discharge_patient_dialog(self):
        discharge_window = tk.Toplevel(self.root)
        discharge_window.title("Discharge Patient")
        discharge_window.geometry("400x300")
        discharge_window.transient(self.root)
        discharge_window.grab_set()
        
        ttk.Label(discharge_window, text="Patient ID:").pack(anchor='w', pady=10, padx=10)
        patient_combo = ttk.Combobox(discharge_window, values=[
            pid for pid, patient in self.hospital.patients.items() 
            if patient.status == "Admitted"
        ])
        patient_combo.pack(fill='x', pady=5, padx=10)
        
        ttk.Label(discharge_window, text="Discharge Notes:").pack(anchor='w', pady=5, padx=10)
        notes_entry = scrolledtext.ScrolledText(discharge_window, height=6, width=50)
        notes_entry.pack(fill='x', pady=5, padx=10)
        
        def discharge():
            try:
                patient_id = patient_combo.get()
                discharge_notes = notes_entry.get(1.0, tk.END).strip()
                
                if not patient_id:
                    messagebox.showerror("Error", "Please select a patient")
                    return
                
                success, message = self.hospital.discharge_patient(patient_id, discharge_notes)
                if success:
                    messagebox.showinfo("Success", message)
                    discharge_window.destroy()
                    self.refresh_patient_list()
                    self.update_recent_activities()
                else:
                    messagebox.showerror("Error", message)
            except Exception as e:
                messagebox.showerror("Error", f"Discharge failed: {str(e)}")
        
        ttk.Button(discharge_window, text="Discharge Patient", command=discharge).pack(pady=10)
    
    def medical_records_dialog(self):
        record_window = tk.Toplevel(self.root)
        record_window.title("Medical Records")
        record_window.geometry("600x500")
        record_window.transient(self.root)
        record_window.grab_set()
        
        ttk.Label(record_window, text="Patient ID:").pack(anchor='w', pady=5, padx=10)
        patient_combo = ttk.Combobox(record_window, values=list(self.hospital.patients.keys()))
        patient_combo.pack(fill='x', pady=5, padx=10)
        patient_combo.bind('<<ComboboxSelected>>', lambda e: self.load_patient_records(patient_combo.get(), record_window))
        
        # Records display
        records_frame = ttk.Frame(record_window)
        records_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        self.records_text = scrolledtext.ScrolledText(records_frame, height=20, width=70)
        self.records_text.pack(fill='both', expand=True)
    
    def load_patient_records(self, patient_id, window):
        if patient_id in self.hospital.patients:
            patient = self.hospital.patients[patient_id]
            self.records_text.delete(1.0, tk.END)
            
            self.records_text.insert(tk.END, f"Medical Records for {patient.name} ({patient_id})\n")
            self.records_text.insert(tk.END, "="*50 + "\n\n")
            
            for record_id in patient.medical_history:
                if record_id in self.hospital.medical_records:
                    record = self.hospital.medical_records[record_id]
                    self.records_text.insert(tk.END, f"Date: {record.date}\n")
                    self.records_text.insert(tk.END, f"Type: {record.record_type}\n")
                    self.records_text.insert(tk.END, f"Diagnosis: {record.diagnosis}\n")
                    self.records_text.insert(tk.END, f"Treatment: {record.treatment}\n")
                    if record.medication:
                        self.records_text.insert(tk.END, "Medications:\n")
                        for med in record.medication:
                            if isinstance(med, dict):
                                self.records_text.insert(tk.END, f"  - {med.get('name', 'Unknown')}: {med.get('dosage', '')}\n")
                    self.records_text.insert(tk.END, "-"*40 + "\n\n")
    
    def view_patient_details(self, event):
        selection = self.patient_tree.selection()
        if selection:
            item = self.patient_tree.item(selection[0])
            patient_id = item['values'][0]
            
            if patient_id in self.hospital.patients:
                patient = self.hospital.patients[patient_id]
                
                details_window = tk.Toplevel(self.root)
                details_window.title(f"Patient Details - {patient_id}")
                details_window.geometry("500x400")
                
                # Create notebook for different details
                notebook = ttk.Notebook(details_window)
                notebook.pack(fill='both', expand=True, padx=10, pady=10)
                
                # Basic info tab
                basic_frame = ttk.Frame(notebook)
                notebook.add(basic_frame, text="Basic Information")
                
                info_text = scrolledtext.ScrolledText(basic_frame, height=15, width=60)
                info_text.pack(fill='both', expand=True, padx=10, pady=10)
                
                info_text.insert(tk.END, f"Patient ID: {patient.id}\n")
                info_text.insert(tk.END, f"Name: {patient.name}\n")
                info_text.insert(tk.END, f"Contact: {patient.contact}\n")
                info_text.insert(tk.END, f"Address: {patient.address}\n")
                info_text.insert(tk.END, f"Date of Birth: {patient.dob}\n")
                info_text.insert(tk.END, f"Gender: {patient.gender}\n")
                info_text.insert(tk.END, f"Blood Group: {patient.blood_group}\n")
                info_text.insert(tk.END, f"Emergency Contact: {patient.emergency_contact}\n")
                info_text.insert(tk.END, f"Status: {patient.status}\n")
                if patient.admission_date:
                    info_text.insert(tk.END, f"Admission Date: {patient.admission_date}\n")
                if patient.discharge_date:
                    info_text.insert(tk.END, f"Discharge Date: {patient.discharge_date}\n")
                if patient.room_number:
                    info_text.insert(tk.END, f"Room: {patient.room_number}\n")
                if patient.assigned_doctor:
                    info_text.insert(tk.END, f"Assigned Doctor: {patient.assigned_doctor}\n")
                
                info_text.config(state=tk.DISABLED)
                
                # Medical history tab
                history_frame = ttk.Frame(notebook)
                notebook.add(history_frame, text="Medical History")
                
                history_text = scrolledtext.ScrolledText(history_frame, height=15, width=60)
                history_text.pack(fill='both', expand=True, padx=10, pady=10)
                
                for record_id in patient.medical_history:
                    if record_id in self.hospital.medical_records:
                        record = self.hospital.medical_records[record_id]
                        history_text.insert(tk.END, f"Date: {record.date}\n")
                        history_text.insert(tk.END, f"Type: {record.record_type}\n")
                        history_text.insert(tk.END, f"Diagnosis: {record.diagnosis}\n")
                        history_text.insert(tk.END, f"Treatment: {record.treatment}\n")
                        history_text.insert(tk.END, "-"*40 + "\n")
                
                history_text.config(state=tk.DISABLED)
    
    def search_patients(self):
        search_term = self.patient_search.get().lower()
        if not search_term:
            self.refresh_patient_list()
            return
        
        # Clear existing data
        for item in self.patient_tree.get_children():
            self.patient_tree.delete(item)
        
        # Add filtered patients to treeview
        for patient_id, patient in self.hospital.patients.items():
            if (search_term in patient.name.lower() or 
                search_term in patient.id.lower() or
                search_term in patient.contact.lower()):
                
                self.patient_tree.insert('', 'end', values=(
                    patient_id,
                    patient.name,
                    patient.contact,
                    patient.status,
                    patient.room_number or "N/A",
                    patient.assigned_doctor or "N/A",
                    patient.admission_date or "N/A"
                ))
    
    def refresh_patient_list(self):
        # Clear existing data
        for item in self.patient_tree.get_children():
            self.patient_tree.delete(item)
        
        # Add patients to treeview
        for patient_id, patient in self.hospital.patients.items():
            self.patient_tree.insert('', 'end', values=(
                patient_id,
                patient.name,
                patient.contact,
                patient.status,
                patient.room_number or "N/A",
                patient.assigned_doctor or "N/A",
                patient.admission_date or "N/A"
            ))
    
    # Doctor Management Methods
    def filter_doctors(self):
        specialization = self.doctor_specialization.get()
        if not specialization:
            self.refresh_doctor_list()
            return
        
        # Clear existing data
        for item in self.doctor_tree.get_children():
            self.doctor_tree.delete(item)
        
        # Add filtered doctors to treeview
        for doctor_id, doctor in self.hospital.doctors.items():
            if doctor.specialization == specialization:
                self.doctor_tree.insert('', 'end', values=(
                    doctor_id,
                    doctor.name,
                    doctor.specialization,
                    doctor.contact,
                    doctor.department or "N/A",
                    "Yes" if doctor.available else "No",
                    f"₹{doctor.consultation_fee}"
                ))
    
    def refresh_doctor_list(self):
        # Clear existing data
        for item in self.doctor_tree.get_children():
            self.doctor_tree.delete(item)
        
        # Add doctors to treeview
        for doctor_id, doctor in self.hospital.doctors.items():
            self.doctor_tree.insert('', 'end', values=(
                doctor_id,
                doctor.name,
                doctor.specialization,
                doctor.contact,
                doctor.department or "N/A",
                "Yes" if doctor.available else "No",
                f"₹{doctor.consultation_fee}"
            ))
    
    # Appointment Management Methods
    def book_appointment(self):
        try:
            patient_id = self.app_patient_id.get()
            doctor_id = self.app_doctor.get()
            appointment_date = f"{self.app_date.get()} {self.app_time.get()}"
            purpose = self.app_purpose.get()
            priority = self.app_priority.get()
            
            if not all([patient_id, doctor_id, appointment_date, purpose]):
                messagebox.showerror("Error", "Please fill all fields")
                return
            
            appointment_id = self.hospital.schedule_appointment(patient_id, doctor_id, appointment_date, purpose, priority)
            if appointment_id:
                messagebox.showinfo("Success", f"Appointment booked successfully!\nAppointment ID: {appointment_id}")
                self.clear_appointment_form()
                self.refresh_appointment_list()
                self.update_recent_activities()
            else:
                messagebox.showerror("Error", "Failed to book appointment")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to book appointment: {str(e)}")
    
    def clear_appointment_form(self):
        self.app_patient_id.set('')
        self.app_doctor.set('')
        self.app_purpose.delete(0, tk.END)
        self.app_priority.set("Normal")
    
    def refresh_appointment_list(self):
        # Clear existing data
        for item in self.appointment_tree.get_children():
            self.appointment_tree.delete(item)
        
        # Add appointments to treeview
        for appointment_id, appointment in self.hospital.appointments.items():
            patient_name = self.hospital.patients[appointment.patient_id].name if appointment.patient_id in self.hospital.patients else "Unknown"
            doctor_name = self.hospital.doctors[appointment.doctor_id].name if appointment.doctor_id in self.hospital.doctors else "Unknown"
            
            self.appointment_tree.insert('', 'end', values=(
                appointment_id,
                patient_name,
                doctor_name,
                appointment.appointment_date,
                appointment.purpose,
                appointment.status,
                appointment.priority
            ))
    
    def show_appointment_menu(self, event):
        selection = self.appointment_tree.selection()
        if selection:
            self.appointment_menu.post(event.x_root, event.y_root)
    
    def mark_appointment_completed(self):
        selection = self.appointment_tree.selection()
        if selection:
            item = self.appointment_tree.item(selection[0])
            appointment_id = item['values'][0]
            
            if appointment_id in self.hospital.appointments:
                appointment = self.hospital.appointments[appointment_id]
                appointment.status = "Completed"
                self.hospital.storage.save_data("appointments", appointment_id, self.hospital.appointment_to_dict(appointment))
                self.refresh_appointment_list()
                messagebox.showinfo("Success", "Appointment marked as completed")
    
    def cancel_appointment(self):
        selection = self.appointment_tree.selection()
        if selection:
            item = self.appointment_tree.item(selection[0])
            appointment_id = item['values'][0]
            
            if appointment_id in self.hospital.appointments:
                appointment = self.hospital.appointments[appointment_id]
                appointment.status = "Cancelled"
                self.hospital.storage.save_data("appointments", appointment_id, self.hospital.appointment_to_dict(appointment))
                self.refresh_appointment_list()
                messagebox.showinfo("Success", "Appointment cancelled")
    
    # Billing Methods
    def load_patient_bills(self, event):
        patient_id = self.bill_patient_id.get()
        if patient_id in self.hospital.patients:
            patient = self.hospital.patients[patient_id]
            
            # Clear existing data
            for item in self.bills_tree.get_children():
                self.bills_tree.delete(item)
            
            # Add bills to treeview
            for bill_id in patient.bills:
                if bill_id in self.hospital.bills:
                    bill = self.hospital.bills[bill_id]
                    self.bills_tree.insert('', 'end', values=(
                        bill_id,
                        bill.bill_date,
                        f"₹{bill.final_amount:.2f}",
                        bill.payment_status
                    ))
    
    def generate_bill_gui(self):
        try:
            patient_id = self.bill_patient_id.get()
            bill_type = self.bill_type.get()
            
            if not patient_id:
                messagebox.showerror("Error", "Please select a patient")
                return
            
            if bill_type == "Final":
                bill_id = self.hospital.generate_bill(patient_id)
                if bill_id:
                    self.view_bill_details_gui(bill_id)
                    self.load_patient_bills(None)
                    messagebox.showinfo("Success", f"Final bill generated successfully!\nBill ID: {bill_id}")
                else:
                    messagebox.showerror("Error", "Failed to generate bill")
            else:
                messagebox.showinfo("Info", f"Bill type '{bill_type}' generation will be implemented soon")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate bill: {str(e)}")
    
    def view_bill_details(self, event):
        selection = self.bills_tree.selection()
        if selection:
            item = self.bills_tree.item(selection[0])
            bill_id = item['values'][0]
            self.view_bill_details_gui(bill_id)
    
    def view_bill_details_gui(self, bill_id):
        if bill_id in self.hospital.bills:
            bill = self.hospital.bills[bill_id]
            patient = self.hospital.patients[bill.patient_id]
            
            self.bill_text.delete(1.0, tk.END)
            
            # Format bill nicely
            self.bill_text.insert(tk.END, " " * 20 + "HOSPITAL BILL\n")
            self.bill_text.insert(tk.END, "=" * 60 + "\n\n")
            self.bill_text.insert(tk.END, f"Bill ID: {bill.bill_id}\n")
            self.bill_text.insert(tk.END, f"Patient: {patient.name} ({patient.id})\n")
            self.bill_text.insert(tk.END, f"Bill Date: {bill.bill_date}\n")
            self.bill_text.insert(tk.END, f"Due Date: {bill.due_date}\n\n")
            
            self.bill_text.insert(tk.END, "Itemized Charges:\n")
            self.bill_text.insert(tk.END, "-" * 60 + "\n")
            
            for item in bill.items:
                description = item['description']
                amount = item['amount']
                quantity = item.get('quantity', 1)
                self.bill_text.insert(tk.END, f"{description:<40} ₹{amount:>8.2f}\n")
            
            self.bill_text.insert(tk.END, "-" * 60 + "\n")
            self.bill_text.insert(tk.END, f"{'Subtotal:':<40} ₹{bill.total_amount:>8.2f}\n")
            self.bill_text.insert(tk.END, f"{'Tax (18%):':<40} ₹{bill.tax:>8.2f}\n")
            self.bill_text.insert(tk.END, f"{'Discount:':<40} ₹{bill.discount:>8.2f}\n")
            self.bill_text.insert(tk.END, f"{'Total Amount:':<40} ₹{bill.final_amount:>8.2f}\n\n")
            
            self.bill_text.insert(tk.END, f"Payment Status: {bill.payment_status}\n")
            if bill.paid_amount > 0:
                self.bill_text.insert(tk.END, f"Paid Amount: ₹{bill.paid_amount:.2f}\n")
                self.bill_text.insert(tk.END, f"Balance: ₹{(bill.final_amount - bill.paid_amount):.2f}\n")
            
            self.bill_text.insert(tk.END, "\n" + "=" * 60 + "\n")
            self.bill_text.insert(tk.END, " " * 15 + "Thank you for choosing our hospital!\n")
    
    def add_service_dialog(self):
        messagebox.showinfo("Info", "Service addition feature will be implemented in the next version")
    
    def mark_bill_paid(self):
        selection = self.bills_tree.selection()
        if selection:
            item = self.bills_tree.item(selection[0])
            bill_id = item['values'][0]
            
            if bill_id in self.hospital.bills:
                bill = self.hospital.bills[bill_id]
                bill.payment_status = "Paid"
                bill.paid_amount = bill.final_amount
                bill.payment_method = "Cash"
                
                self.hospital.storage.save_data("bills", bill_id, self.hospital.bill_to_dict(bill))
                self.load_patient_bills(None)
                self.view_bill_details_gui(bill_id)
                messagebox.showinfo("Success", "Bill marked as paid")
    
    # Pharmacy Methods
    def refresh_pharmacy_list(self):
        # Clear existing data
        for item in self.pharmacy_tree.get_children():
            self.pharmacy_tree.delete(item)
        
        # Add pharmacy items to treeview
        for medicine_id, medicine in self.hospital.pharmacy_items.items():
            self.pharmacy_tree.insert('', 'end', values=(
                medicine_id,
                medicine.name,
                f"₹{medicine.price:.2f}",
                medicine.quantity,
                medicine.category,
                medicine.expiry_date
            ))
    
    def add_medicine_dialog(self):
        add_window = tk.Toplevel(self.root)
        add_window.title("Add Medicine")
        add_window.geometry("400x500")
        add_window.transient(self.root)
        add_window.grab_set()
        
        fields = [
            ("Name *", "med_name"),
            ("Manufacturer *", "med_manufacturer"),
            ("Price *", "med_price"),
            ("Quantity *", "med_quantity"),
            ("Category *", "med_category"),
            ("Expiry Date (YYYY-MM-DD) *", "med_expiry"),
            ("Prescription Required", "med_prescription"),
            ("Supplier", "med_supplier"),
            ("Batch Number", "med_batch")
        ]
        
        med_vars = {}
        for i, (label, var_name) in enumerate(fields):
            ttk.Label(add_window, text=label).grid(row=i, column=0, sticky='w', pady=5, padx=10)
            if "Category" in label:
                category_var = tk.StringVar()
                category_combo = ttk.Combobox(add_window, textvariable=category_var, 
                                             values=["Analgesic", "Antibiotic", "Cardiac", "Diabetes", "Respiratory", "Other"])
                category_combo.grid(row=i, column=1, sticky='ew', pady=5, padx=10)
                med_vars[var_name] = category_var
            elif "Prescription" in label:
                prescription_var = tk.BooleanVar()
                prescription_cb = ttk.Checkbutton(add_window, variable=prescription_var)
                prescription_cb.grid(row=i, column=1, sticky='w', pady=5, padx=10)
                med_vars[var_name] = prescription_var
            else:
                entry = ttk.Entry(add_window, width=20)
                entry.grid(row=i, column=1, sticky='ew', pady=5, padx=10)
                med_vars[var_name] = entry
        
        def add_medicine():
            try:
                # Validate required fields
                required = ['med_name', 'med_manufacturer', 'med_price', 'med_quantity', 'med_category', 'med_expiry']
                for field in required:
                    value = med_vars[field].get() if hasattr(med_vars[field], 'get') else med_vars[field]
                    if not value:
                        messagebox.showerror("Error", f"Please fill all required fields")
                        return
                
                medicine_id = self.hospital.storage.get_next_id("pharmacy", "MED")
                medicine = PharmacyItem(
                    medicine_id,
                    med_vars['med_name'].get(),
                    med_vars['med_manufacturer'].get(),
                    float(med_vars['med_price'].get()),
                    int(med_vars['med_quantity'].get()),
                    med_vars['med_expiry'].get(),
                    med_vars['med_category'].get(),
                    med_vars['med_prescription'].get() if 'med_prescription' in med_vars else False
                )
                
                if 'med_supplier' in med_vars:
                    medicine.supplier = med_vars['med_supplier'].get()
                if 'med_batch' in med_vars:
                    medicine.batch_number = med_vars['med_batch'].get()
                
                self.hospital.pharmacy_items[medicine_id] = medicine
                self.hospital.storage.save_data("pharmacy", medicine_id, self.hospital.pharmacy_to_dict(medicine))
                
                messagebox.showinfo("Success", f"Medicine added successfully!\nMedicine ID: {medicine_id}")
                add_window.destroy()
                self.refresh_pharmacy_list()
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to add medicine: {str(e)}")
        
        ttk.Button(add_window, text="Add Medicine", command=add_medicine).grid(row=len(fields), column=0, columnspan=2, pady=20)
    
    def update_stock_dialog(self):
        selection = self.pharmacy_tree.selection()
        if not selection:
            messagebox.showerror("Error", "Please select a medicine to update")
            return
        
        item = self.pharmacy_tree.item(selection[0])
        medicine_id = item['values'][0]
        
        if medicine_id in self.hospital.pharmacy_items:
            medicine = self.hospital.pharmacy_items[medicine_id]
            
            update_window = tk.Toplevel(self.root)
            update_window.title("Update Stock")
            update_window.geometry("300x200")
            update_window.transient(self.root)
            update_window.grab_set()
            
            ttk.Label(update_window, text=f"Medicine: {medicine.name}").pack(pady=10)
            ttk.Label(update_window, text=f"Current Stock: {medicine.quantity}").pack(pady=5)
            
            ttk.Label(update_window, text="New Quantity:").pack(pady=5)
            quantity_var = tk.StringVar(value=str(medicine.quantity))
            quantity_entry = ttk.Entry(update_window, textvariable=quantity_var)
            quantity_entry.pack(pady=5)
            
            def update_stock():
                try:
                    new_quantity = int(quantity_var.get())
                    medicine.quantity = new_quantity
                    self.hospital.storage.save_data("pharmacy", medicine_id, self.hospital.pharmacy_to_dict(medicine))
                    messagebox.showinfo("Success", "Stock updated successfully!")
                    update_window.destroy()
                    self.refresh_pharmacy_list()
                except ValueError:
                    messagebox.showerror("Error", "Please enter a valid number")
            
            ttk.Button(update_window, text="Update Stock", command=update_stock).pack(pady=10)
    
    def prescribe_medicine_dialog(self):
        prescribe_window = tk.Toplevel(self.root)
        prescribe_window.title("Prescribe Medicine")
        prescribe_window.geometry("500x400")
        prescribe_window.transient(self.root)
        prescribe_window.grab_set()
        
        ttk.Label(prescribe_window, text="Patient ID:").pack(anchor='w', pady=5, padx=10)
        patient_combo = ttk.Combobox(prescribe_window, values=list(self.hospital.patients.keys()))
        patient_combo.pack(fill='x', pady=5, padx=10)
        
        ttk.Label(prescribe_window, text="Doctor ID:").pack(anchor='w', pady=5, padx=10)
        doctor_combo = ttk.Combobox(prescribe_window, values=list(self.hospital.doctors.keys()))
        doctor_combo.pack(fill='x', pady=5, padx=10)
        
        ttk.Label(prescribe_window, text="Medicine:").pack(anchor='w', pady=5, padx=10)
        medicine_combo = ttk.Combobox(prescribe_window, values=list(self.hospital.pharmacy_items.keys()))
        medicine_combo.pack(fill='x', pady=5, padx=10)
        
        ttk.Label(prescribe_window, text="Quantity:").pack(anchor='w', pady=5, padx=10)
        quantity_entry = ttk.Entry(prescribe_window)
        quantity_entry.pack(fill='x', pady=5, padx=10)
        
        ttk.Label(prescribe_window, text="Dosage:").pack(anchor='w', pady=5, padx=10)
        dosage_entry = ttk.Entry(prescribe_window)
        dosage_entry.pack(fill='x', pady=5, padx=10)
        
        ttk.Label(prescribe_window, text="Duration:").pack(anchor='w', pady=5, padx=10)
        duration_entry = ttk.Entry(prescribe_window)
        duration_entry.pack(fill='x', pady=5, padx=10)
        
        def prescribe():
            try:
                patient_id = patient_combo.get()
                doctor_id = doctor_combo.get()
                medicine_id = medicine_combo.get()
                quantity = int(quantity_entry.get())
                dosage = dosage_entry.get()
                duration = duration_entry.get()
                
                if not all([patient_id, doctor_id, medicine_id, dosage, duration]):
                    messagebox.showerror("Error", "Please fill all fields")
                    return
                
                success, message = self.hospital.prescribe_medicine(patient_id, doctor_id, medicine_id, quantity, dosage, duration)
                if success:
                    messagebox.showinfo("Success", message)
                    prescribe_window.destroy()
                    self.refresh_pharmacy_list()
                else:
                    messagebox.showerror("Error", message)
                    
            except ValueError:
                messagebox.showerror("Error", "Please enter valid quantity")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to prescribe medicine: {str(e)}")
        
        ttk.Button(prescribe_window, text="Prescribe Medicine", command=prescribe).pack(pady=10)
    
    def save_prescription(self):
        messagebox.showinfo("Info", "Prescription saving feature will be implemented in the next version")
    
    # Laboratory Methods
    def order_lab_test_gui(self):
        try:
            selection = self.tests_listbox.curselection()
            if not selection:
                messagebox.showerror("Error", "Please select a test")
                return
            
            test_name = self.tests_listbox.get(selection[0]).split(' - ')[0]
            patient_id = self.lab_patient_id.get()
            doctor_id = self.lab_doctor_id.get()
            
            if not all([patient_id, doctor_id]):
                messagebox.showerror("Error", "Please select patient and doctor")
                return
            
            # Get sample type from catalog
            sample_type = "Blood"  # default
            for test_info in self.hospital.lab_tests_catalog.values():
                if test_info["name"] == test_name:
                    sample_type = test_info["sample"]
                    break
            
            test_id = self.hospital.order_lab_test(patient_id, doctor_id, test_name, sample_type)
            if test_id:
                messagebox.showinfo("Success", f"Lab test ordered successfully!\nTest ID: {test_id}")
                self.refresh_lab_tests_list()
            else:
                messagebox.showerror("Error", "Failed to order lab test")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to order lab test: {str(e)}")
    
    def refresh_lab_tests_list(self):
        # Clear existing data
        for item in self.lab_tests_tree.get_children():
            self.lab_tests_tree.delete(item)
        
        # Add lab tests to treeview
        for test_id, test in self.hospital.lab_tests.items():
            patient_name = self.hospital.patients[test.patient_id].name if test.patient_id in self.hospital.patients else "Unknown"
            
            self.lab_tests_tree.insert('', 'end', values=(
                test_id,
                patient_name,
                test.test_name,
                test.status,
                test.result or "Pending"
            ))
    
    def load_lab_test_details(self, event):
        selection = self.lab_tests_tree.selection()
        if selection:
            item = self.lab_tests_tree.item(selection[0])
            test_id = item['values'][0]
            
            if test_id in self.hospital.lab_tests:
                test = self.hospital.lab_tests[test_id]
                
                self.lab_result_text.delete(1.0, tk.END)
                self.lab_result_text.insert(tk.END, f"Test ID: {test.test_id}\n")
                self.lab_result_text.insert(tk.END, f"Test Name: {test.test_name}\n")
                self.lab_result_text.insert(tk.END, f"Patient: {test.patient_id}\n")
                self.lab_result_text.insert(tk.END, f"Doctor: {test.doctor_id}\n")
                self.lab_result_text.insert(tk.END, f"Test Date: {test.test_date}\n")
                self.lab_result_text.insert(tk.END, f"Sample Type: {test.sample_type}\n")
                self.lab_result_text.insert(tk.END, f"Status: {test.status}\n")
                self.lab_result_text.insert(tk.END, f"Cost: ₹{test.cost:.2f}\n\n")
                self.lab_result_text.insert(tk.END, f"Result:\n{test.result}\n")
    
    def update_lab_result(self):
        selection = self.lab_tests_tree.selection()
        if selection:
            item = self.lab_tests_tree.item(selection[0])
            test_id = item['values'][0]
            
            if test_id in self.hospital.lab_tests:
                result = simpledialog.askstring("Lab Result", "Enter test result:")
                if result:
                    test = self.hospital.lab_tests[test_id]
                    test.result = result
                    self.hospital.storage.save_data("lab_tests", test_id, self.hospital.lab_test_to_dict(test))
                    self.refresh_lab_tests_list()
                    self.load_lab_test_details(None)
                    messagebox.showinfo("Success", "Test result updated")
    
    def mark_test_complete(self):
        selection = self.lab_tests_tree.selection()
        if selection:
            item = self.lab_tests_tree.item(selection[0])
            test_id = item['values'][0]
            
            if test_id in self.hospital.lab_tests:
                test = self.hospital.lab_tests[test_id]
                test.status = "Completed"
                test.report_date = datetime.now().strftime("%Y-%m-%d")
                self.hospital.storage.save_data("lab_tests", test_id, self.hospital.lab_test_to_dict(test))
                self.refresh_lab_tests_list()
                messagebox.showinfo("Success", "Test marked as completed")
    
    # Room Management Methods
    def filter_rooms(self):
        room_type = self.room_type_filter.get()
        status_filter = self.room_status_filter.get()
        
        # Clear existing data
        for item in self.room_tree.get_children():
            self.room_tree.delete(item)
        
        # Add filtered rooms to treeview
        for room_number, room in self.hospital.rooms.items():
            if room_type != "All" and room.room_type != room_type:
                continue
            
            if status_filter == "Available" and not room.available:
                continue
            elif status_filter == "Occupied" and room.available:
                continue
            
            self.room_tree.insert('', 'end', values=(
                room_number,
                room.room_type,
                room.floor,
                room.wing,
                f"₹{room.rate_per_day}",
                "Available" if room.available else "Occupied",
                len(room.current_patients),
                room.nurse_assigned or "N/A"
            ))
    
    def refresh_room_list(self):
        # Clear existing data
        for item in self.room_tree.get_children():
            self.room_tree.delete(item)
        
        # Add rooms to treeview
        for room_number, room in self.hospital.rooms.items():
            self.room_tree.insert('', 'end', values=(
                room_number,
                room.room_type,
                room.floor,
                room.wing,
                f"₹{room.rate_per_day}",
                "Available" if room.available else "Occupied",
                len(room.current_patients),
                room.nurse_assigned or "N/A"
            ))
    
    # Reports Methods
    def generate_report(self):
        report_type = self.report_type.get()
        date_from = self.report_date_from.get()
        date_to = self.report_date_to.get()
        
        try:
            if report_type == "Patient Admission Report":
                report_content = self.generate_patient_admission_report(date_from, date_to)
            elif report_type == "Billing Report":
                report_content = self.generate_billing_report(date_from, date_to)
            elif report_type == "Doctor Performance Report":
                report_content = self.generate_doctor_performance_report(date_from, date_to)
            elif report_type == "Room Utilization Report":
                report_content = self.generate_room_utilization_report()
            elif report_type == "Pharmacy Stock Report":
                report_content = self.generate_pharmacy_stock_report()
            elif report_type == "Lab Tests Report":
                report_content = self.generate_lab_tests_report(date_from, date_to)
            elif report_type == "Financial Summary":
                report_content = self.generate_financial_summary(date_from, date_to)
            elif report_type == "Patient Discharge Summary":
                report_content = self.generate_patient_discharge_summary(date_from, date_to)
            else:
                report_content = f"Report type '{report_type}' is not implemented yet."
            
            self.report_text.delete(1.0, tk.END)
            self.report_text.insert(1.0, report_content)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to generate report: {str(e)}")
    
    def generate_patient_admission_report(self, date_from, date_to):
        report = "PATIENT ADMISSION REPORT\n"
        report += "=" * 80 + "\n"
        report += f"Period: {date_from} to {date_to}\n"
        report += f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += "=" * 80 + "\n\n"
        
        total_admissions = 0
        for patient in self.hospital.patients.values():
            if patient.admission_date and date_from <= patient.admission_date[:10] <= date_to:
                total_admissions += 1
                report += f"Patient ID: {patient.id}\n"
                report += f"Name: {patient.name}\n"
                report += f"Admission Date: {patient.admission_date}\n"
                report += f"Assigned Doctor: {patient.assigned_doctor or 'N/A'}\n"
                report += f"Room: {patient.room_number or 'N/A'}\n"
                report += f"Status: {patient.status}\n"
                report += "-" * 40 + "\n"
        
        report += f"\nTotal Admissions in period: {total_admissions}\n"
        return report
    
    def generate_billing_report(self, date_from, date_to):
        report = "BILLING REPORT\n"
        report += "=" * 80 + "\n"
        report += f"Period: {date_from} to {date_to}\n"
        report += f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += "=" * 80 + "\n\n"
        
        total_revenue = Decimal('0.00')
        pending_bills = 0
        paid_bills = 0
        
        for bill in self.hospital.bills.values():
            if date_from <= bill.bill_date <= date_to:
                report += f"Bill ID: {bill.bill_id}\n"
                report += f"Patient: {bill.patient_id}\n"
                report += f"Date: {bill.bill_date}\n"
                report += f"Amount: ₹{bill.final_amount:.2f}\n"
                report += f"Status: {bill.payment_status}\n"
                report += "-" * 40 + "\n"
                
                total_revenue += bill.final_amount
                if bill.payment_status == "Pending":
                    pending_bills += 1
                elif bill.payment_status == "Paid":
                    paid_bills += 1
        
        report += f"\nSummary:\n"
        report += f"Total Revenue: ₹{total_revenue:.2f}\n"
        report += f"Paid Bills: {paid_bills}\n"
        report += f"Pending Bills: {pending_bills}\n"
        
        return report
    
    def generate_doctor_performance_report(self, date_from, date_to):
        report = "DOCTOR PERFORMANCE REPORT\n"
        report += "=" * 80 + "\n"
        report += f"Period: {date_from} to {date_to}\n"
        report += f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += "=" * 80 + "\n\n"
        
        doctor_stats = {}
        for doctor in self.hospital.doctors.values():
            doctor_stats[doctor.id] = {
                'name': doctor.name,
                'specialization': doctor.specialization,
                'patients': 0,
                'appointments': 0
            }
        
        # Count patients
        for patient in self.hospital.patients.values():
            if patient.assigned_doctor and patient.assigned_doctor in doctor_stats:
                if patient.admission_date and date_from <= patient.admission_date[:10] <= date_to:
                    doctor_stats[patient.assigned_doctor]['patients'] += 1
        
        # Count appointments
        for appointment in self.hospital.appointments.values():
            if appointment.doctor_id in doctor_stats:
                if date_from <= appointment.appointment_date[:10] <= date_to:
                    doctor_stats[appointment.doctor_id]['appointments'] += 1
        
        for stats in doctor_stats.values():
            report += f"Doctor: {stats['name']}\n"
            report += f"Specialization: {stats['specialization']}\n"
            report += f"Patients Treated: {stats['patients']}\n"
            report += f"Appointments: {stats['appointments']}\n"
            report += "-" * 40 + "\n"
        
        return report
    
    def generate_room_utilization_report(self):
        report = "ROOM UTILIZATION REPORT\n"
        report += "=" * 80 + "\n"
        report += f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += "=" * 80 + "\n\n"
        
        total_rooms = len(self.hospital.rooms)
        occupied_rooms = sum(1 for room in self.hospital.rooms.values() if not room.available)
        available_rooms = total_rooms - occupied_rooms
        
        report += f"Total Rooms: {total_rooms}\n"
        report += f"Occupied Rooms: {occupied_rooms}\n"
        report += f"Available Rooms: {available_rooms}\n"
        report += f"Utilization Rate: {(occupied_rooms/total_rooms*100):.1f}%\n\n"
        
        report += "Room Details:\n"
        report += "-" * 40 + "\n"
        for room in self.hospital.rooms.values():
            report += f"Room {room.number} ({room.room_type}): {'Occupied' if not room.available else 'Available'}\n"
            if room.current_patients:
                report += f"  Patients: {', '.join(room.current_patients)}\n"
        
        return report
    
    def generate_pharmacy_stock_report(self):
        report = "PHARMACY STOCK REPORT\n"
        report += "=" * 80 + "\n"
        report += f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += "=" * 80 + "\n\n"
        
        total_items = len(self.hospital.pharmacy_items)
        low_stock = sum(1 for item in self.hospital.pharmacy_items.values() if item.quantity < 50)
        out_of_stock = sum(1 for item in self.hospital.pharmacy_items.values() if item.quantity == 0)
        
        report += f"Total Medicine Items: {total_items}\n"
        report += f"Low Stock (<50): {low_stock}\n"
        report += f"Out of Stock: {out_of_stock}\n\n"
        
        report += "Medicine Stock Details:\n"
        report += "-" * 60 + "\n"
        for medicine in self.hospital.pharmacy_items.values():
            status = "✓ Adequate" if medicine.quantity >= 50 else "⚠ Low" if medicine.quantity > 0 else "✗ Out of Stock"
            report += f"{medicine.name:<20} {medicine.quantity:>4} units {status}\n"
        
        return report
    
    def generate_lab_tests_report(self, date_from, date_to):
        report = "LAB TESTS REPORT\n"
        report += "=" * 80 + "\n"
        report += f"Period: {date_from} to {date_to}\n"
        report += f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += "=" * 80 + "\n\n"
        
        total_tests = 0
        completed_tests = 0
        pending_tests = 0
        
        for test in self.hospital.lab_tests.values():
            if date_from <= test.test_date <= date_to:
                total_tests += 1
                if test.status == "Completed":
                    completed_tests += 1
                else:
                    pending_tests += 1
        
        report += f"Total Tests: {total_tests}\n"
        report += f"Completed Tests: {completed_tests}\n"
        report += f"Pending Tests: {pending_tests}\n"
        report += f"Completion Rate: {(completed_tests/total_tests*100 if total_tests > 0 else 0):.1f}%\n\n"
        
        report += "Recent Tests:\n"
        report += "-" * 40 + "\n"
        for test in list(self.hospital.lab_tests.values())[-10:]:
            report += f"{test.test_date}: {test.test_name} - {test.status}\n"
        
        return report
    
    def generate_financial_summary(self, date_from, date_to):
        report = "FINANCIAL SUMMARY REPORT\n"
        report += "=" * 80 + "\n"
        report += f"Period: {date_from} to {date_to}\n"
        report += f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += "=" * 80 + "\n\n"
        
        total_revenue = Decimal('0.00')
        room_revenue = Decimal('0.00')
        doctor_revenue = Decimal('0.00')
        pharmacy_revenue = Decimal('0.00')
        lab_revenue = Decimal('0.00')
        
        for bill in self.hospital.bills.values():
            if date_from <= bill.bill_date <= date_to:
                total_revenue += bill.final_amount
                
                # Categorize revenue (simplified)
                for item in bill.items:
                    desc = item['description'].lower()
                    amount = Decimal(str(item['amount']))
                    if 'room' in desc:
                        room_revenue += amount
                    elif 'doctor' in desc or 'consultation' in desc:
                        doctor_revenue += amount
                    elif 'medicine' in desc:
                        pharmacy_revenue += amount
                    elif 'lab' in desc or 'test' in desc:
                        lab_revenue += amount
        
        report += "Revenue Breakdown:\n"
        report += "-" * 40 + "\n"
        report += f"Room Charges:    ₹{room_revenue:>10.2f}\n"
        report += f"Doctor Fees:     ₹{doctor_revenue:>10.2f}\n"
        report += f"Pharmacy:        ₹{pharmacy_revenue:>10.2f}\n"
        report += f"Laboratory:      ₹{lab_revenue:>10.2f}\n"
        report += f"{'Total Revenue:':<15} ₹{total_revenue:>10.2f}\n\n"
        
        # Calculate taxes
        tax_amount = total_revenue * Decimal('0.18')
        net_revenue = total_revenue - tax_amount
        
        report += f"Tax (18%):       ₹{tax_amount:>10.2f}\n"
        report += f"Net Revenue:     ₹{net_revenue:>10.2f}\n"
        
        return report
    
    def generate_patient_discharge_summary(self, date_from, date_to):
        report = "PATIENT DISCHARGE SUMMARY\n"
        report += "=" * 80 + "\n"
        report += f"Period: {date_from} to {date_to}\n"
        report += f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        report += "=" * 80 + "\n\n"
        
        discharged_patients = []
        for patient in self.hospital.patients.values():
            if patient.discharge_date and date_from <= patient.discharge_date[:10] <= date_to:
                discharged_patients.append(patient)
        
        report += f"Total Discharges: {len(discharged_patients)}\n\n"
        
        for patient in discharged_patients:
            report += f"Patient: {patient.name} ({patient.id})\n"
            report += f"Admission: {patient.admission_date}\n"
            report += f"Discharge: {patient.discharge_date}\n"
            
            # Calculate length of stay
            if patient.admission_date and patient.discharge_date:
                adm_date = datetime.strptime(patient.admission_date, "%Y-%m-%d %H:%M:%S")
                dis_date = datetime.strptime(patient.discharge_date, "%Y-%m-%d %H:%M:%S")
                stay_days = (dis_date - adm_date).days
                report += f"Length of Stay: {stay_days} days\n"
            
            report += f"Assigned Doctor: {patient.assigned_doctor or 'N/A'}\n"
            report += f"Room: {patient.room_number or 'N/A'}\n"
            report += "-" * 40 + "\n"
        
        return report
    
    def export_report(self):
        report_content = self.report_text.get(1.0, tk.END)
        if not report_content.strip():
            messagebox.showerror("Error", "No report content to export")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("CSV files", "*.csv"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w') as f:
                    f.write(report_content)
                messagebox.showinfo("Success", f"Report exported to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to export report: {str(e)}")
    
    def print_report(self):
        messagebox.showinfo("Print", "Print functionality will be implemented in the next version")
    
    # Analytics Methods
    def show_patient_stats(self):
        self.analytics_text.delete(1.0, tk.END)
        
        total_patients = len(self.hospital.patients)
        admitted_patients = sum(1 for p in self.hospital.patients.values() if p.status == "Admitted")
        discharged_patients = sum(1 for p in self.hospital.patients.values() if p.status == "Discharged")
        
        # Age distribution
        age_groups = {'0-18': 0, '19-35': 0, '36-50': 0, '51-65': 0, '65+': 0}
        for patient in self.hospital.patients.values():
            try:
                birth_year = int(patient.dob[:4])
                current_year = datetime.now().year
                age = current_year - birth_year
                
                if age <= 18:
                    age_groups['0-18'] += 1
                elif age <= 35:
                    age_groups['19-35'] += 1
                elif age <= 50:
                    age_groups['36-50'] += 1
                elif age <= 65:
                    age_groups['51-65'] += 1
                else:
                    age_groups['65+'] += 1
            except:
                pass
        
        self.analytics_text.insert(tk.END, "PATIENT STATISTICS\n")
        self.analytics_text.insert(tk.END, "=" * 50 + "\n\n")
        self.analytics_text.insert(tk.END, f"Total Patients: {total_patients}\n")
        self.analytics_text.insert(tk.END, f"Currently Admitted: {admitted_patients}\n")
        self.analytics_text.insert(tk.END, f"Discharged: {discharged_patients}\n\n")
        
        self.analytics_text.insert(tk.END, "Age Distribution:\n")
        for group, count in age_groups.items():
            percentage = (count / total_patients * 100) if total_patients > 0 else 0
            self.analytics_text.insert(tk.END, f"  {group}: {count} ({percentage:.1f}%)\n")
    
    def show_revenue_analytics(self):
        self.analytics_text.delete(1.0, tk.END)
        
        total_revenue = Decimal('0.00')
        monthly_revenue = defaultdict(Decimal)
        
        for bill in self.hospital.bills.values():
            if bill.payment_status == "Paid":
                total_revenue += bill.final_amount
                month = bill.bill_date[:7]  # YYYY-MM
                monthly_revenue[month] += bill.final_amount
        
        self.analytics_text.insert(tk.END, "REVENUE ANALYTICS\n")
        self.analytics_text.insert(tk.END, "=" * 50 + "\n\n")
        self.analytics_text.insert(tk.END, f"Total Revenue: ₹{total_revenue:.2f}\n\n")
        
        self.analytics_text.insert(tk.END, "Monthly Revenue:\n")
        for month in sorted(monthly_revenue.keys()):
            self.analytics_text.insert(tk.END, f"  {month}: ₹{monthly_revenue[month]:.2f}\n")
    
    def show_doctor_performance(self):
        self.analytics_text.delete(1.0, tk.END)
        
        doctor_stats = {}
        for doctor in self.hospital.doctors.values():
            doctor_stats[doctor.id] = {
                'name': doctor.name,
                'patients': len(doctor.patients_assigned),
                'revenue': Decimal('0.00')
            }
        
        # Calculate revenue per doctor
        for bill in self.hospital.bills.values():
            if bill.payment_status == "Paid":
                patient_id = bill.patient_id
                if patient_id in self.hospital.patients:
                    doctor_id = self.hospital.patients[patient_id].assigned_doctor
                    if doctor_id in doctor_stats:
                        # Add consultation fee
                        doctor_stats[doctor_id]['revenue'] += self.hospital.doctors[doctor_id].consultation_fee
        
        self.analytics_text.insert(tk.END, "DOCTOR PERFORMANCE\n")
        self.analytics_text.insert(tk.END, "=" * 50 + "\n\n")
        
        for stats in doctor_stats.values():
            self.analytics_text.insert(tk.END, f"Dr. {stats['name']}\n")
            self.analytics_text.insert(tk.END, f"  Patients: {stats['patients']}\n")
            self.analytics_text.insert(tk.END, f"  Revenue: ₹{stats['revenue']:.2f}\n")
            self.analytics_text.insert(tk.END, "-" * 30 + "\n")
    
    def show_room_utilization(self):
        self.analytics_text.delete(1.0, tk.END)
        
        room_types = defaultdict(lambda: {'total': 0, 'occupied': 0})
        
        for room in self.hospital.rooms.values():
            room_types[room.room_type]['total'] += 1
            if not room.available:
                room_types[room.room_type]['occupied'] += 1
        
        self.analytics_text.insert(tk.END, "ROOM UTILIZATION ANALYTICS\n")
        self.analytics_text.insert(tk.END, "=" * 50 + "\n\n")
        
        for room_type, stats in room_types.items():
            utilization = (stats['occupied'] / stats['total'] * 100) if stats['total'] > 0 else 0
            self.analytics_text.insert(tk.END, f"{room_type}:\n")
            self.analytics_text.insert(tk.END, f"  Total: {stats['total']}\n")
            self.analytics_text.insert(tk.END, f"  Occupied: {stats['occupied']}\n")
            self.analytics_text.insert(tk.END, f"  Utilization: {utilization:.1f}%\n")
            self.analytics_text.insert(tk.END, "-" * 30 + "\n")
    
    def show_pharmacy_analytics(self):
        self.analytics_text.delete(1.0, tk.END)
        
        total_stock_value = Decimal('0.00')
        category_stats = defaultdict(lambda: {'count': 0, 'value': Decimal('0.00')})
        
        for medicine in self.hospital.pharmacy_items.values():
            stock_value = medicine.price * medicine.quantity
            total_stock_value += stock_value
            category_stats[medicine.category]['count'] += 1
            category_stats[medicine.category]['value'] += stock_value
        
        self.analytics_text.insert(tk.END, "PHARMACY ANALYTICS\n")
        self.analytics_text.insert(tk.END, "=" * 50 + "\n\n")
        self.analytics_text.insert(tk.END, f"Total Stock Value: ₹{total_stock_value:.2f}\n\n")
        
        self.analytics_text.insert(tk.END, "Category Breakdown:\n")
        for category, stats in category_stats.items():
            self.analytics_text.insert(tk.END, f"  {category}:\n")
            self.analytics_text.insert(tk.END, f"    Items: {stats['count']}\n")
            self.analytics_text.insert(tk.END, f"    Value: ₹{stats['value']:.2f}\n")
    
    def show_appointment_analytics(self):
        self.analytics_text.delete(1.0, tk.END)
        
        status_counts = defaultdict(int)
        doctor_appointments = defaultdict(int)
        
        for appointment in self.hospital.appointments.values():
            status_counts[appointment.status] += 1
            doctor_appointments[appointment.doctor_id] += 1
        
        self.analytics_text.insert(tk.END, "APPOINTMENT ANALYTICS\n")
        self.analytics_text.insert(tk.END, "=" * 50 + "\n\n")
        
        self.analytics_text.insert(tk.END, "Appointment Status:\n")
        for status, count in status_counts.items():
            self.analytics_text.insert(tk.END, f"  {status}: {count}\n")
        
        self.analytics_text.insert(tk.END, "\nAppointments per Doctor:\n")
        for doctor_id, count in doctor_appointments.items():
            doctor_name = self.hospital.doctors[doctor_id].name if doctor_id in self.hospital.doctors else doctor_id
            self.analytics_text.insert(tk.END, f"  Dr. {doctor_name}: {count}\n")
    
    # Navigation Methods
    def show_patient_tab(self):
        self.notebook.select(1)  # Patients tab
    
    def show_appointment_tab(self):
        self.notebook.select(3)  # Appointments tab
    
    def show_pharmacy_tab(self):
        self.notebook.select(5)  # Pharmacy tab
    
    def show_lab_tab(self):
        self.notebook.select(6)  # Laboratory tab
    
    def show_billing_tab(self):
        self.notebook.select(4)  # Billing tab
    
    def show_reports_tab(self):
        self.notebook.select(8)  # Reports tab

# ==================== MAIN APPLICATION ====================
if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = HospitalGUI(root)
        
        # Add some styling
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors
        style.configure('TFrame', background='#f0f8ff')
        style.configure('TLabel', background='#f0f8ff', font=('Arial', 10))
        style.configure('TButton', font=('Arial', 10), background='#4CAF50', foreground='white')
        style.map('TButton', background=[('active', '#45a049')])
        style.configure('Treeview', font=('Arial', 9))
        style.configure('Treeview.Heading', font=('Arial', 10, 'bold'))
        
        root.mainloop()
    except Exception as e:
        print(f"Error starting application: {e}")
        import traceback
        traceback.print_exc()
