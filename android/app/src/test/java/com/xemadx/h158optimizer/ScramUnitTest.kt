package com.xemadx.h158optimizer

import org.junit.Assert.assertEquals
import org.junit.Test

class ScramUnitTest {
    @Test
    fun scramProofMatchesVerifiedPythonVector() {
        val proof = H158ApiClient.computeScramProof(
            password = "TestPass123",
            saltHex = "0102030405060708090a0b0c0d0e0f10",
            iterations = 1000,
            cnonce = "aa".repeat(16),
            snonce = "bb".repeat(16) + "SERVERXYZ"
        )
        assertEquals(
            "2d908216c18e7b5c45b6cb1a5b1bf21fe93dae57e2cab63a6f43ab0385b26736",
            proof
        )
    }

    @Test
    fun bandBitmaskRoundTrip() {
        val hex = H158ApiClient.bandsToHex(listOf(1, 3, 7, 40))
        assertEquals("8000000045", hex)
        assertEquals(listOf(1, 3, 7, 40), H158ApiClient.hexToBands(hex))
    }

    @Test
    fun modeMappingIsAccurate() {
        assertEquals("nsa", H158ApiClient.modeKeyFromState("00", "0", "0"))
        assertEquals("sa", H158ApiClient.modeKeyFromState("00", "1", "0"))
        assertEquals("sa_nsa", H158ApiClient.modeKeyFromState("00", "2", "0"))
        assertEquals("4g", H158ApiClient.modeKeyFromState("03", "0", "0"))
    }
}
