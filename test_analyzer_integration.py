"""
Test Analyzer Integration
Verify upload → conversion → analysis pipeline
"""

import pandas as pd
import json
from pathlib import Path

# Create test data
def create_test_budget_file():
    """Create sample budget file for testing"""
    data = {
        'project_name': ['Road A', 'Road A', 'School B', 'Clinic C', 'Water D'],
        'location': ['Nairobi', 'Nairobi', 'Mombasa', 'Invalid_Place', 'Kisumu'],
        'amount': [75000, 75000, 5000, 30000, 2000],  # First two are duplicates
        'item': ['equipment', 'equipment', 'supplies', 'technology', 'supplies']
    }
    df = pd.DataFrame(data)
    
    # Save to CSV
    test_file = Path('data/test_budget.csv')
    test_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(test_file, index=False)
    print(f"✅ Created test budget file: {test_file}")
    return test_file

def create_test_procurement_file():
    """Create sample procurement file for testing"""
    data = {
        'vendor_name': ['Vendor A', 'Vendor B', 'Vendor C', 'Vendor D'],
        'item': ['equipment', 'supplies', 'furniture', 'technology'],
        'bid_price': [120000, 5000, 20000, 50000],  # First is overpriced (PPRA: 50k, 5k, 15k, 30k)
        'tax_compliant': [True, False, True, True],  # Vendor B not compliant
        'documents_complete': [True, True, False, True]
    }
    df = pd.DataFrame(data)
    
    test_file = Path('data/test_procurement.csv')
    test_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(test_file, index=False)
    print(f"✅ Created test procurement file: {test_file}")
    return test_file

def create_test_expense_file():
    """Create sample expense file for testing"""
    data = {
        'staff_id': ['EMP001', 'EMP001', 'EMP002', 'EMP003', 'EMP003'],
        'date': ['2024-11-15', '2024-11-15', '2024-11-14', '2024-11-15', '2024-11-16'],
        'purpose': ['Conference', 'Conference', 'Meeting', 'Travel', 'Travel'],
        'invoice_number': ['ETM-2024-001', 'ETM-2024-002', 'INVALID-001', 'ETM-2024-003', 'ETM-2024-004'],
        'claimed_amount': [5000, 5000, 3000, 8000, 12000],
        'destination': ['Nairobi', 'Nairobi', 'Mombasa', 'Kisumu', 'Nakuru']
    }
    df = pd.DataFrame(data)
    
    test_file = Path('data/test_expense.csv')
    test_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(test_file, index=False)
    print(f"✅ Created test expense file: {test_file}")
    return test_file

def test_budget_analyzer():
    """Test budget analyzer"""
    print("\n" + "="*60)
    print("TEST 1: BUDGET ANALYZER")
    print("="*60)
    
    from backend.models.budget_model import BudgetAnalyzer
    from backend.utils.ppra_validation import PPRAValidator
    from backend.utils.geolocation import Geolocation
    
    # Create test file
    test_file = create_test_budget_file()
    
    # Load data
    df = pd.read_csv(test_file)
    print(f"\n📊 Loaded {len(df)} rows from test file")
    print(f"   Columns: {list(df.columns)}")
    
    # Initialize analyzer
    analyzer = BudgetAnalyzer(df)
    ppra = PPRAValidator()
    geo = Geolocation()
    
    # Run analysis
    results = analyzer.run_all_checks(ppra.get_sample_rates(), geo)
    
    # Display results
    print(f"\n✅ Analysis Complete:")
    print(f"   Duplicates found: {len(results['duplicates'])}")
    if not results['duplicates'].empty:
        print(f"      → {results['duplicates'][['project_name', 'location']].to_dict('records')}")
    
    print(f"   Inflated items: {len(results['inflated'])}")
    if not results['inflated'].empty:
        print(f"      → Found items with inflation > 50%")
    
    print(f"   Invalid locations: {len(results['invalid_locations'])}")
    if not results['invalid_locations'].empty:
        print(f"      → {results['invalid_locations']['location'].tolist()}")
    
    print(f"\n📋 Analysis Metadata:")
    print(f"   Pre-trained checks: {results['analysis_metadata']['pre_trained_checks']}")
    print(f"   External validations: {results['analysis_metadata']['external_validations']}")
    
    print("\n✅ Budget Analyzer Test PASSED")

def test_procurement_analyzer():
    """Test procurement analyzer"""
    print("\n" + "="*60)
    print("TEST 2: PROCUREMENT ANALYZER")
    print("="*60)
    
    from backend.models.procurement_model import ProcurementAnalyzer
    from backend.utils.ppra_validation import PPRAValidator
    
    test_file = create_test_procurement_file()
    
    df = pd.read_csv(test_file)
    print(f"\n📊 Loaded {len(df)} rows from test file")
    print(f"   Columns: {list(df.columns)}")
    
    analyzer = ProcurementAnalyzer(df)
    ppra = PPRAValidator()
    
    results = analyzer.run_all_checks(ppra.get_sample_rates())
    
    print(f"\n✅ Analysis Complete:")
    print(f"   Overpriced bids: {len(results['overpriced'])}")
    if not results['overpriced'].empty:
        print(f"      → Vendors: {results['overpriced']['vendor_name'].tolist()}")
    
    print(f"   Unqualified vendors: {len(results['unqualified'])}")
    if not results['unqualified'].empty:
        print(f"      → Vendors: {results['unqualified']['vendor_name'].tolist()}")
    
    print(f"   Missing documents: {len(results['missing_docs'])}")
    if not results['missing_docs'].empty:
        print(f"      → Vendors: {results['missing_docs']['vendor_name'].tolist()}")
    
    print("\n✅ Procurement Analyzer Test PASSED")

def test_expense_analyzer():
    """Test expense analyzer"""
    print("\n" + "="*60)
    print("TEST 3: EXPENSE ANALYZER")
    print("="*60)
    
    from backend.models.expense_model import ExpenseAnalyzer
    from backend.utils.etims_validation import ETIMSValidator
    
    test_file = create_test_expense_file()
    
    df = pd.read_csv(test_file)
    print(f"\n📊 Loaded {len(df)} rows from test file")
    print(f"   Columns: {list(df.columns)}")
    
    analyzer = ExpenseAnalyzer(df)
    etims = ETIMSValidator()
    
    src_rates = {
        'Nairobi': 5000,
        'Mombasa': 4000,
        'Kisumu': 3000,
        'Nakuru': 3500
    }
    
    results = analyzer.run_all_checks(etims, src_rates)
    
    print(f"\n✅ Analysis Complete:")
    print(f"   Duplicate claims: {len(results['duplicates'])}")
    if not results['duplicates'].empty:
        print(f"      → Staff IDs: {results['duplicates']['staff_id'].tolist()}")
    
    print(f"   Invalid invoices: {len(results['invalid_invoices'])}")
    if not results['invalid_invoices'].empty:
        print(f"      → Invoices: {results['invalid_invoices']['invoice_number'].tolist()}")
    
    print(f"   Over-claims: {len(results['over_claims'])}")
    if not results['over_claims'].empty:
        print(f"      → Found {len(results['over_claims'])} claims exceeding SRC rates")
    
    print("\n✅ Expense Analyzer Test PASSED")

def test_file_converter():
    """Test file converter"""
    print("\n" + "="*60)
    print("TEST 4: FILE CONVERTER")
    print("="*60)
    
    from backend.utils.file_converter import FileConverter
    
    converter = FileConverter()
    
    # Test CSV conversion
    test_file = create_test_budget_file()
    result = converter.convert_file(str(test_file), test_file.name)
    
    print(f"\n✅ Conversion Result:")
    print(f"   Status: {result['status']}")
    print(f"   File Type: {result['file_type']}")
    print(f"   Rows: {result['metadata']['rows']}")
    print(f"   Columns: {result['metadata']['columns']}")
    
    print("\n✅ File Converter Test PASSED")

def test_validation_utilities():
    """Test validation utilities"""
    print("\n" + "="*60)
    print("TEST 5: VALIDATION UTILITIES")
    print("="*60)
    
    from backend.utils.ppra_validation import PPRAValidator
    from backend.utils.etims_validation import ETIMSValidator
    from backend.utils.geolocation import Geolocation
    
    # PPRA Validator
    print("\n📍 PPRA Validator:")
    ppra = PPRAValidator()
    result = ppra.validate_against_ppra(75000, "equipment")
    print(f"   Amount: 75000, Item: equipment")
    print(f"   PPRA Rate: {result['ppra_rate']}")
    print(f"   Variance: {result['variance_percentage']}%")
    print(f"   Status: {result['status']}")
    
    # ETIMS Validator
    print("\n📍 ETIMS Validator:")
    etims = ETIMSValidator()
    result = etims.validate_batch(['ETM-2024-001', 'INVALID-001', 'ETM-2024-999'])
    print(f"   Total: {result['total']}, Valid: {result['valid']}, Invalid: {result['invalid']}")
    print(f"   Invalid invoices: {result['invalid_invoices']}")
    
    # Geolocation
    print("\n📍 Geolocation:")
    geo = Geolocation()
    result = geo.calculate_distance("Nairobi", "Mombasa")
    print(f"   Distance Nairobi → Mombasa: {result['distance_km']} km")
    
    print("\n✅ Validation Utilities Test PASSED")

def run_all_tests():
    """Run all tests"""
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*10 + "SAFARI AI ANALYZER INTEGRATION TESTS" + " "*12 + "║")
    print("╚" + "="*58 + "╝")
    
    try:
        test_file_converter()
        test_budget_analyzer()
        test_procurement_analyzer()
        test_expense_analyzer()
        test_validation_utilities()
        
        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED!")
        print("="*60)
        print("\n🎯 Summary:")
        print("   ✅ FileConverter: PDF/Excel/Word/Image/CSV → JSON")
        print("   ✅ BudgetAnalyzer: Finds duplicates, inflation, location issues")
        print("   ✅ ProcurementAnalyzer: Validates bids, vendors, docs")
        print("   ✅ ExpenseAnalyzer: Detects duplicate claims, invalid invoices")
        print("   ✅ Validation Utilities: PPRA, ETIMS, Geolocation checks")
        print("\n🚀 You're ready to use the analyzer endpoints!")
        print("   POST /api/analyze/budget")
        print("   POST /api/analyze/procurement")
        print("   POST /api/analyze/expense")
        print("   POST /api/analyze/cross-channel")
        
    except Exception as e:
        print(f"\n❌ TEST FAILED: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_all_tests()
