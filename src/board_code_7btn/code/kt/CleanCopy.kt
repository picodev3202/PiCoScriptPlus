object CleanCopy : MainObject.WithThisFile() {
    override fun main(args: Args) {
        println("$objectName.main ${args.file}")
        println("$objectName.main ${args.devProject.rootPlace}")
        val suitPlace = args.file.parent.parent.parent
        println("$objectName.main $suitPlace")
    }

    @JvmStatic
    fun main(args: Array<String>) = MainObject(this, args) {
        localPathToCurrentSourceFile..""
    }
}