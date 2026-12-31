package com.xemadx.h158optimizer

object SharedSession {
    @Volatile var client: H158ApiClient? = null
    @Volatile var optimizer: OptimizerEngine? = null
}
