#pragma once

#include <lib/subghz/protocols/base.h>

#include "SubGhzReceivedData.hpp"

class SubGhzReceivedDataImpl : public SubGhzReceivedData {
private:
    uint32_t frequency;
    SubGhzProtocolDecoderBase* decoder;

public:
    SubGhzReceivedDataImpl(SubGhzProtocolDecoderBase* decoder, uint32_t frequency) {
        this->frequency = frequency;
        this->decoder = decoder;
    }

    const char* GetProtocolName() {
        return decoder->protocol->name;
    }

    // Momentum has get_hash_data_long() which returns the raw key.
    // Unleashed doesn't (its get_hash_data() returns only 8 bits), so read the key from the decoded text:
    // Princeton: "Key:0x00ABCDEF", SMC5326: "Key:ABCDEF0"
    uint32_t GetHash() {
        FuriString* dataString = furi_string_alloc();
        decoder->protocol->decoder->get_string(decoder, dataString);

        uint32_t key = 0;
        const char* keyPrefix = "Key:";
        size_t keyStart = furi_string_search_str(dataString, keyPrefix, 0);
        if(keyStart != FURI_STRING_FAILURE) {
            const char* cstr = furi_string_get_cstr(dataString);
            key = (uint32_t)strtoul(cstr + keyStart + strlen(keyPrefix), NULL, 16);
        }
        furi_string_free(dataString);

        return key;
    }

    int GetTE() {
        FuriString* dataString = furi_string_alloc();
        decoder->protocol->decoder->get_string(decoder, dataString);

        const char* tePrefix = "Te:";
        size_t teStart = furi_string_search_str(dataString, tePrefix, 0);
        if(teStart == FURI_STRING_FAILURE) {
            return -1;
        }

        const char* cstr = furi_string_get_cstr(dataString);
        const char* startPtr = cstr + teStart + strlen(tePrefix);
        int te = strtol(startPtr, NULL, 10);
        furi_string_free(dataString);

        return te;
    }

    uint32_t GetFrequency() {
        return frequency;
    }
};
