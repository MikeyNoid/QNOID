"""SmartSelect v0.4.0 established software inventory.

Preserves independently recorded source fingerprints.
No IBM connections or hardware execution operations.
"""

import importlib.metadata

import smartselect_v040_presubmission as pre

from smartselect_v040_core import require


def expected_software_inventory():

    return {
        'smartselect_v040_bound_storage.py': 'e19bbb0fa9520617ec48e12022326b187d044a8e0db6d23c1d82f32698ec43e0',
        'smartselect_v040_bound_storage.sha256': 'd835973ee90ce9e2be2c008c50f05f9ae1b7fa83d62000b90719f14e1cd56a1e',
        'smartselect_v040_bundle.py': '7f3752cf1bf9675f742d7a46a1d854a1177218e083bc07884d5c8da118c31873',
        'smartselect_v040_bundle.sha256': 'ff03c3d6cd9ff3085ca5820793d806face81a215a5ab740cc43b3f54a29a3796',
        'smartselect_v040_compatibility.py': '823e445dd6a0ab035c504e90d2f21258bfa70b6eeb07a095c2b803dff07b6ce3',
        'smartselect_v040_compatibility.sha256': '73fadaca32974c7de35fc1d57d60a63134cda357d74ed5bd159dc1a862380f85',
        'smartselect_v040_controller.py': '5f2d1b16fa2c1980c18c1c910730c716cddd8615f66942445c1751e2e752f8d0',
        'smartselect_v040_controller.sha256': 'bb598ae46a33bb22381ab446d16197890c10165cf3891c20419fa13074f4731d',
        'smartselect_v040_core.py': 'cf1aadc5c15de369924a6521411b7b024a4c262d02f604ccdedcf9868097d62b',
        'smartselect_v040_core.sha256': '2dfdb5be9d7c144db13bd9eb3c65be56497166deb58ce71a14bcf42cdab1700d',
        'smartselect_v040_evidence_authorization.py': 'a5c26a7d6af928573ea08932c04bd732c5248273a62919f3cf6661e9ae9ca164',
        'smartselect_v040_evidence_authorization.sha256': 'dba56a083e27baa1265e6a1c3c59ff97b295cd1631ea1eddd39246ce55bc7306',
        'smartselect_v040_evidence_storage.py': '913a0179359e52e5228142cb2378ae19ebef1f4859bff1ec72e9190857ed0927',
        'smartselect_v040_evidence_storage.sha256': 'e623a98e8102d6a49bea870e59e087dd170a928a5473bbb1222f4a3849b38b8f',
        'smartselect_v040_execution.py': 'b81417b8eff95f317ee7b707b9e9538c1eeb73f13f42c474775066888514eeaf',
        'smartselect_v040_execution.sha256': 'e78592935769d4d4fb2bebbcf7718eadf9230a762f9d20e9373fd61b2cfc1435',
        'smartselect_v040_execution_binding.py': 'ed1eb8fe20ddb5d70867bcc8ea5920e75be606d57abe7be0d546a04fd778468c',
        'smartselect_v040_execution_binding.sha256': '05dfc0e545f703eab5ffbdad9ab0804cc74d07ff743c552174edcc593ad2641f',
        'smartselect_v040_execution_storage.py': 'd50b7dc6538722ad2f62a117a4f163cda2efb766d8541f18a50372a314aad00b',
        'smartselect_v040_execution_storage.sha256': '454eab85dec6b42fc6f3fc26a84fd4fadd95c7d9ca4602bc72637b7638210987',
        'smartselect_v040_final_controller.py': 'ddc157c80aee96428e71d45cd9042db569e08a39fbd3b4b5ebe530289d3a8625',
        'smartselect_v040_final_controller.sha256': '454c1dedb3f9fbd3d51b234025e3ba12ce1bb2159a88c4ca85db992afedd2145',
        'smartselect_v040_final_recovery.py': '3a5bb5e3f0a24585764682568900a91ca56fa22ffada16604651ef778f1a5416',
        'smartselect_v040_final_recovery.sha256': '95976825dbefc0e6b482efd24cc65af18d5eeeeb30cc4cdf113e8968ff0b61a7',
        'smartselect_v040_hardware_descriptor.py': '0308f6764980a7397f06ae378f4e4b9ccedeb30c95b02353fdbf15a5a5ce18fc',
        'smartselect_v040_hardware_descriptor.sha256': '621eb99f05a8bc8dcae3f91336aecfc377f49829b2f3247df2b675f0de0bda3f',
        'smartselect_v040_hardware_evidence.py': 'dfbb98b968fc38c2c17c2ac452dee69bab010e625c14115b3c77eaa380c2c1d1',
        'smartselect_v040_hardware_evidence.sha256': 'bc62e598874c4095e0f50c031fc2493feac7c52b5f6af832e72ed524bb817a26',
        'smartselect_v040_hardware_preview.py': 'acc0309b4a631470ab95aa27a1566e1407c28a448574f5c936916166ab479444',
        'smartselect_v040_hardware_preview.sha256': '62cee93fe36e5d531412e3741bd988080eba32ac9115baa053e05bf4503fdcab',
        'smartselect_v040_hardware_session.py': 'f2c21b43304489a91054e45c2fd2ad90217630ed4cd6ff3cd596de1ddbec34d1',
        'smartselect_v040_hardware_session.sha256': 'b68d7e82030da1700d547835072a71a2f2601967720ec7e90cbd37ea88e664d9',
        'smartselect_v040_integrated_controller.py': 'fe54164a46a4e8a5595617351eb4faa721d883ab6f31fc745a00e1f6ab5d354a',
        'smartselect_v040_integrated_controller.sha256': '6c46be43873479e424901c55719ce50216477c4e0cc21d96a6601f573c3ede06',
        'smartselect_v040_plan.py': 'd0afad8bd8432bd64fc5dd41f4f4b53d7cded91653997f381d7ea677cc66b7db',
        'smartselect_v040_plan.sha256': 'e838303323e81fcd1630ada2fda631659655ebdbdedb8a547141612261dfc9af',
        'smartselect_v040_planning_pathway.py': 'a2aba6f28b1eaa6479d7fbfffc67705bbf0816f2fb5d2c3b99e6a36f8e8ed49f',
        'smartselect_v040_planning_pathway.sha256': '2e91a422f43ff3e9ab6398315354664b4a0a96d6c5d4445bdfbec37e14f104c5',
        'smartselect_v040_presubmission.py': '7d2f351d2f3657028d8d6a8390dd88b0647e74d38d92f9dcef638a709575c8d0',
        'smartselect_v040_presubmission.sha256': 'a9cf7f9abe24050c783cdbe9e709a18c11d27b447f80efd6d9cfb6774055bda8',
        'smartselect_v040_recovery.py': '182bb895b549f4610d4b704eecf72b2ffcb920a8a28b78173513d9fc0a89ca0c',
        'smartselect_v040_recovery.sha256': '50290131091f7af3f49e22fea6f15432fe1c573021d24b1b5efa413e4060900d',
        'smartselect_v040_results.py': '132d67fdb7a5eaed937a5022a2967a27e96a05ce4b5df37c0b7fec1cf8e6f50a',
        'smartselect_v040_results.sha256': 'efcb506fc851a09500a2d3eecbe5c06d7d8ada0c9ecf8fe2d713f2d99e9fcf8e',
        'smartselect_v040_scientific_planning.py': 'b01e7dd8673cd2d4ce27ff85742707e074b3c98d32e930dc231cc11fb46e28d3',
        'smartselect_v040_scientific_planning.sha256': 'f7bed81398d82de0f649b1b908a9a199669156460e356f064aca23da15434ccb',
        'smartselect_v040_session.py': '838fafaec4c70c0f83a72a6ac33c285ead9476037d3f19019bb853357c5c298b',
        'smartselect_v040_session.sha256': '1585f308799b411b449a48032aba52f315021085f125ea68366b544cb420a904',
        'smartselect_v040_session_record.py': '656ab31dca7dfa9b7b526f1fd968c17addacf87977f84b5e944a42a139c1ed71',
        'smartselect_v040_session_record.sha256': 'ffea467525f04117749e04ffd4ec078826f7834b2878b1f7f16842867bf77a04',
        'smartselect_v040_storage.py': 'bbe29b91a5710b709c1e8ab29380f6804a6fbac08519f18e37ea72156ddd6c9a',
        'smartselect_v040_storage.sha256': 'e7ed61e66bb81b68c995b98d418decd4d39a5599bc63df190e2b313c146e3797',
        'smartselect_v040_submission_state.py': '61116ee3189edc45b7385349f6b0e5f6ca4673a613ec56214bcade2694eb4493',
        'smartselect_v040_submission_state.sha256': 'ea231dbf5f17a023069b6be21f793abe12331764c7f6448d3248daf32843b3e2',
        'tests/test_bundle_regression_v040.py': '30b6ce1b5ab68ae4893f843d5faf1374e427e6396bfd371d14f4885c5379532e',
        'tests/test_bundle_regression_v040.sha256': '853aa7e3cc817cb441888c39b1f1eaf0e2baff0c9c00293a0570d9c16f3cd352',
        'tests/test_calibration_extraction_corrected.py': '433a73b7cc028367f834143ce3c0f83528f6f410281a14cdffc77829ee93f6a9',
        'tests/test_calibration_extraction_corrected.sha256': 'e473302598eed413da7acf69477ae6cae84a86c9e643d4a59cfe03d9dd12ba60',
        'tests/test_circuit_integration_original.py': 'bc5806880acdca4a83b3507cc44672ed69f41891d948255a79de1d369e683fb4',
        'tests/test_circuit_integration_original.sha256': 'd872d802663010d242638a92eae9d9c4e21a246d9f6ce25046c2a62ccdaffbc2',
        'tests/test_compatibility_regression_v040.py': '245c48f5598dec7d62b532ec5098d7a0fcf593c17314493ce5326fcd43f35f6c',
        'tests/test_compatibility_regression_v040.sha256': '6f50477052b2e0a5b073edbe60f7967e34b8f4de26262602e875a8c60592a071',
        'tests/test_compiled_submission_original.py': 'bb5feb1338c129a3461c0c9eef42abf931067de09bdb54ed553e80bf1b0bbffb',
        'tests/test_compiled_submission_original.sha256': 'dd7e7e2fad14c317a7c7b63df92fe0e452daf468022a8bee99fe724fc9029dfb',
        'tests/test_evidence_storage_regression_v040.py': 'de81985dcbc4281a82039e46a27e12a3e353bd05f4a0b57260225b61bbda9042',
        'tests/test_evidence_storage_regression_v040.sha256': '30c524fc959160e3057afe81e397d551ceb19d0dae5265c9ddf6f5548f440fb7',
        'tests/test_execution_regression_v040.py': '81baa3b2dcd4f9121395cd2aa11b71804321db5229bbee29224c9b154e08aa9d',
        'tests/test_execution_regression_v040.sha256': 'f55d0c1d01cc2acfa35ce04aeb0f7b9a4a58b3df4b774593ac36740131788be6',
        'tests/test_execution_storage_v040.py': '03d7f4efb261110c465727f937d6b6100d2ff34724b81f4780aec23568495ded',
        'tests/test_execution_storage_v040.sha256': '3db9e5a1b2c33b8f0d28a1b7e69df9dabc6d1f84f40621709427ac5c8fe92257',
        'tests/test_experiment_planning_original.py': 'bb8e0e46722d0c3e5463a9ecee8292b620417eb3d44e62e256dbae71791028b6',
        'tests/test_experiment_planning_original.sha256': '69f4ee3b6c83a37f7579ee3be4b05f83399b472a31a5ae97a3e0050ddda1cbd1',
        'tests/test_group_selection_original.py': '70446e9cfb25881ffbc193b70863ef6eb46fe31ce13889ca631fc916daa3aaad',
        'tests/test_group_selection_original.sha256': '11cae7350f1266e293302340c5c744dfe7cd364e8900f57d1a53da3768589358',
        'tests/test_planning_pathway_regression_v040.py': '8b3de928564e47d10b8cd1b7e91bcaa168b1464cfa1ab880e5182480c635d0ee',
        'tests/test_planning_pathway_regression_v040.sha256': '0faa1329e80834ab7bd394ba056737c2f9dd4219c89171dc7a9208007338653a',
        'tests/test_presubmission_regression_v040.py': '2ac9970742bd68bc5c3f7212f89f259a0288dd04ded55190669c9ebaecc00d25',
        'tests/test_presubmission_regression_v040.sha256': '51158e17a9d05c988ddc9e0f5d1b131c7fe5693993662fce2bb9186dda7d62d1',
        'tests/test_results_regression_v040.py': '672a7c2f8e74983cf81751b780e6fb968be1209adb1ed012c8ce6d915e50aba5',
        'tests/test_results_regression_v040.sha256': '25ce319c2634ad3f2448f96692339fd4f8d49e17e74c3024ec0626612f04b0f2',
    }


def expected_package_versions():

    return {
        "qiskit": "2.6.3",
        "qiskit-ibm-runtime": "0.53.0",
        "numpy": "2.5.5",
        "scipy": "1.18.1",
    }


def verify_package_versions():

    expected = expected_package_versions()

    actual = {
        name: importlib.metadata.version(name)
        for name in expected
    }

    require(
        actual == expected,
        "Installed package version mismatch",
    )

    return actual


def verify_established_inventory(root):

    expected = expected_software_inventory()

    count = pre.verify_software_inventory(
        root,
        expected,
        expected,
    )

    require(
        count == 80,
        "Established software inventory mismatch",
    )

    return expected
